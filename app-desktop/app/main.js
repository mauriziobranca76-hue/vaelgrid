// Vaelgrid desktop: la finestra del Master e un piccolo server per il tablet dei giocatori.
// Il tablet (stessa rete Wi-Fi) apre in Chrome l'indirizzo mostrato nel pannello del Master.
const { app, BrowserWindow, Menu, shell } = require("electron");
const http = require("http");
const fs = require("fs");
const os = require("os");
const path = require("path");

// i dati salvati restano nella cartella di prima (quando l'app si chiamava Tavolo GdR)
app.setPath("userData", path.join(app.getPath("appData"), "Tavolo GdR"));

const PORTA = 8790;
const PAGINA = path.join(__dirname, "index.html");
const clienti = new Map(); // id -> { res, tablet }
let ultimoStato = null;    // ultima partita, inviata a chi si collega
// pacchetti grafici aggiunti dal Master: restano nella cartella dati dell'app
const cartellaPacchetti = () => path.join(app.getPath("userData"), "pacchetti");
const idPacchetto = n => String(n || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "pacchetto";
function elencoPacchetti() {
  try {
    return fs.readdirSync(cartellaPacchetti()).filter(f => f.endsWith(".json")).map(f => {
      const id = f.slice(0, -5);
      try { const m = JSON.parse(fs.readFileSync(path.join(cartellaPacchetti(), id + ".meta"), "utf8")); return { id, ...m }; }
      catch (e) { return { id, nome: id }; }
    });
  } catch (e) { return []; }
}

function indirizziRete() {
  const out = [];
  for (const lista of Object.values(os.networkInterfaces()))
    for (const a of lista || []) if (a.family === "IPv4" && !a.internal) out.push(a.address);
  return out;
}
const daQuestoPC = req => ["127.0.0.1", "::1", "::ffff:127.0.0.1"].includes(req.socket.remoteAddress);
function invia(msg, tranne) {
  const riga = "data: " + JSON.stringify(msg) + "\n\n";
  for (const [id, c] of clienti) if (id !== tranne) c.res.write(riga);
}
function contaTablet() {
  invia({ tipo: "tablet", n: [...clienti.values()].filter(c => c.tablet).length });
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, "http://x");
  if (req.method === "GET" && (url.pathname === "/" || url.pathname === "/index.html")) {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" });
    fs.createReadStream(PAGINA).pipe(res);
  } else if (req.method === "GET" && url.pathname.startsWith("/suoni/")) {
    // effetti sonori e ambienti: file nella cartella suoni/ accanto a index.html
    const nome = path.basename(decodeURIComponent(url.pathname));
    const tipi = { ".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".m4a": "audio/mp4" };
    const tipo = tipi[path.extname(nome).toLowerCase()];
    const file = path.join(__dirname, "suoni", nome);
    if (!tipo || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { "Content-Type": tipo, "Cache-Control": "public, max-age=86400" });
    fs.createReadStream(file).pipe(res);
  } else if (url.pathname === "/api/info") {
    res.writeHead(200, { "Content-Type": "application/json", "Cache-Control": "no-store" });
    res.end(JSON.stringify({ app: "tavolo-gdr", ruolo: daQuestoPC(req) ? "master" : "tablet", porta: PORTA, indirizzi: indirizziRete() }));
  } else if (url.pathname === "/api/eventi") {
    const id = url.searchParams.get("id") || String(Math.random());
    res.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-store", Connection: "keep-alive" });
    res.write("retry: 2000\n\n");
    clienti.set(id, { res, tablet: !daQuestoPC(req) });
    if (ultimoStato) res.write("data: " + JSON.stringify({ tipo: "stato", da: "server", dati: ultimoStato }) + "\n\n");
    contaTablet();
    const ping = setInterval(() => res.write(": ping\n\n"), 20000);
    req.on("close", () => { clearInterval(ping); clienti.delete(id); contaTablet(); });
  } else if (req.method === "POST" && url.pathname === "/api/stato") {
    let corpo = "";
    req.on("data", d => { corpo += d; if (corpo.length > 20e6) req.destroy(); });
    req.on("end", () => {
      try {
        const m = JSON.parse(corpo);
        if (m.pedine && !m.dati) { // solo pedine: messaggio leggero, anche durante il trascinamento
          if (ultimoStato) {
            if (m.ruolo === "master") ultimoStato = { ...ultimoStato, tokens: m.pedine, nextId: m.nextId || ultimoStato.nextId };
            else {
              const pg = new Map(m.pedine.filter(t => t.kind === "pg").map(t => [t.id, t]));
              ultimoStato = { ...ultimoStato, tokens: (ultimoStato.tokens || []).map(t => pg.has(t.id) ? { ...t, x: pg.get(t.id).x, y: pg.get(t.id).y, piano: pg.get(t.id).piano || 0 } : t) };
            }
          }
          invia({ tipo: "pedine", da: m.da, pedine: m.pedine, nextId: m.nextId }, m.da);
          res.writeHead(204); res.end(); return;
        }
        // la partita "ufficiale" è quella del Master; dal tablet arrivano solo gli spostamenti
        if (m.ruolo === "master" || !ultimoStato) ultimoStato = m.dati;
        else {
          const pg = new Map((m.dati.tokens || []).filter(t => t.kind === "pg").map(t => [t.id, t]));
          const tokens = (ultimoStato.tokens || []).map(t => pg.has(t.id) ? { ...t, x: pg.get(t.id).x, y: pg.get(t.id).y, piano: pg.get(t.id).piano || 0 } : t);
          // zone scoperte: unione, piano per piano
          const a = ultimoStato.rivelate || [], b = m.dati.rivelate || [];
          const rivelate = Array.from({ length: Math.max(a.length, b.length) }, (_, i) => [...new Set([...(a[i] || []), ...(b[i] || [])])]);
          ultimoStato = { ...ultimoStato, tokens, rivelate };
        }
        invia({ tipo: "stato", da: m.da, dati: m.dati }, m.da);
        res.writeHead(204); res.end();
      } catch (e) { res.writeHead(400); res.end(); }
    });
  } else if (url.pathname === "/api/pacchetti" && req.method === "GET") {
    res.writeHead(200, { "Content-Type": "application/json", "Cache-Control": "no-store" });
    res.end(JSON.stringify(elencoPacchetti()));
  } else if (url.pathname.startsWith("/api/pacchetti/") && req.method === "GET") {
    const f = path.join(cartellaPacchetti(), idPacchetto(url.pathname.slice(15)) + ".json");
    if (!fs.existsSync(f)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { "Content-Type": "application/json", "Cache-Control": "no-store" });
    fs.createReadStream(f).pipe(res);
  } else if (url.pathname.startsWith("/api/pacchetti") && daQuestoPC(req) && (req.method === "POST" || req.method === "DELETE")) {
    // solo il Master (questo PC) aggiunge o toglie pacchetti
    if (req.method === "DELETE") {
      const id = idPacchetto(url.pathname.slice(15));
      for (const e of [".json", ".meta"]) fs.rmSync(path.join(cartellaPacchetti(), id + e), { force: true });
      invia({ tipo: "pacchetti" }); res.writeHead(204); res.end(); return;
    }
    const parti = []; let n = 0;
    req.on("data", d => { parti.push(d); n += d.length; if (n > 300e6) req.destroy(); });
    req.on("end", () => {
      try {
        const testo = Buffer.concat(parti).toString("utf8"), p = JSON.parse(testo);
        if (!p || p.vaelgrid !== "pacchetto") throw new Error("non è un pacchetto");
        const id = idPacchetto(p.nome);
        fs.mkdirSync(cartellaPacchetti(), { recursive: true });
        fs.writeFileSync(path.join(cartellaPacchetti(), id + ".json"), testo);
        fs.writeFileSync(path.join(cartellaPacchetti(), id + ".meta"), JSON.stringify({ nome: p.nome, crediti: p.crediti || "", link: p.link || "" }));
        invia({ tipo: "pacchetti" });
        res.writeHead(200, { "Content-Type": "application/json" }); res.end(JSON.stringify({ id }));
      } catch (e) { res.writeHead(400); res.end(); }
    });
  } else { res.writeHead(404); res.end(); }
});

function apri() {
  const win = new BrowserWindow({
    width: 1400, height: 900, show: false, backgroundColor: "#1b1b1b",
    title: "Vaelgrid", icon: path.join(__dirname, "icona.png"),
    webPreferences: { contextIsolation: true, sandbox: true }
  });
  Menu.setApplicationMenu(null);
  win.once("ready-to-show", () => { win.maximize(); win.show(); });
  // F11 schermo intero, F5 ricarica, F12 strumenti
  win.webContents.on("before-input-event", (e, k) => {
    if (k.type !== "keyDown") return;
    if (k.key === "F11") win.setFullScreen(!win.isFullScreen());
    if (k.key === "F5") win.reload();
    if (k.key === "F12") win.webContents.toggleDevTools();
  });
  // i link esterni si aprono nel browser di sistema
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: "deny" }; });
  win.webContents.on("will-navigate", (e, url) => { if (!url.startsWith("http://127.0.0.1:" + PORTA) && !url.startsWith("file:")) { e.preventDefault(); shell.openExternal(url); } });
  // i salvataggi (PNG, partita) chiedono dove salvare, partendo da Download
  win.webContents.session.on("will-download", (e, item) => {
    item.setSaveDialogOptions({ defaultPath: path.join(app.getPath("downloads"), item.getFilename()) });
  });
  // porta occupata (di solito l'app appena chiusa che la sta ancora liberando): riprova per qualche secondo;
  // solo se resta occupata funziona da sola, senza tablet e senza i pacchetti installati
  let tentativi = 0;
  server.on("error", () => {
    if (++tentativi <= 12) setTimeout(() => server.listen(PORTA, "0.0.0.0"), 500);
    else win.loadFile(PAGINA);
  });
  server.on("listening", () => win.loadURL("http://127.0.0.1:" + PORTA + "/"));
  server.listen(PORTA, "0.0.0.0");
}

app.whenReady().then(apri);
app.on("window-all-closed", () => { server.close(); app.quit(); });
