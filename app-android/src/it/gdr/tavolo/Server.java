package it.gdr.tavolo;

import android.content.res.AssetManager;
import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.NetworkInterface;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Lo stesso piccolo server dell'app desktop (app-desktop/app/main.js), per far fare al tablet da Master:
 * la pagina, /api/info, gli eventi (SSE) verso i dispositivi collegati e /api/stato per gli aggiornamenti.
 * I pacchetti grafici aggiunti dal Master stanno nella cartella dati dell'app e arrivano anche ai dispositivi collegati.
 */
class Server extends Thread {
    static final int PORTA = 8790;
    private final AssetManager assets;
    private final java.io.File cartellaPacchetti;
    private ServerSocket socket;
    private final Map<String, Cliente> clienti = new ConcurrentHashMap<>();
    private JSONObject ultimoStato = null;

    static class Cliente {
        final OutputStream out; final boolean tablet;
        Cliente(OutputStream o, boolean t) { out = o; tablet = t; }
    }

    Server(AssetManager a, java.io.File dati) {
        assets = a; cartellaPacchetti = new java.io.File(dati, "pacchetti");
        setDaemon(true); setName("vaelgrid-server");
    }

    /** Apre la porta; false se è occupata. */
    boolean apri() {
        try {
            socket = new ServerSocket();
            socket.setReuseAddress(true);
            socket.bind(new InetSocketAddress(PORTA));
            start();
            Thread ping = new Thread(new Runnable() { public void run() {
                while (!socket.isClosed()) {
                    try { Thread.sleep(20000); } catch (InterruptedException e) { return; }
                    scriviATutti(": ping\n\n", null);
                }
            }});
            ping.setDaemon(true); ping.start();
            return true;
        } catch (IOException e) { return false; }
    }

    void chiudi() { try { if (socket != null) socket.close(); } catch (IOException ignored) {} }

    @Override public void run() {
        while (!socket.isClosed()) {
            try {
                final Socket s = socket.accept();
                Thread t = new Thread(new Runnable() { public void run() { gestisci(s); } });
                t.setDaemon(true); t.start();
            } catch (IOException e) { if (socket.isClosed()) return; }
        }
    }

    private static boolean locale(Socket s) { InetAddress a = s.getInetAddress(); return a != null && a.isLoopbackAddress(); }

    static List<String> indirizziRete() {
        List<String> out = new ArrayList<>();
        try {
            for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (!n.isUp() || n.isLoopback()) continue;
                for (InetAddress a : Collections.list(n.getInetAddresses()))
                    if (a instanceof Inet4Address) out.add(a.getHostAddress());
            }
        } catch (Exception ignored) {}
        return out;
    }

    private void gestisci(Socket s) {
        try {
            InputStream in = new BufferedInputStream(s.getInputStream());
            OutputStream out = s.getOutputStream();
            String riga = leggiRiga(in);
            if (riga == null || riga.isEmpty()) { s.close(); return; }
            String[] p = riga.split(" ");
            String metodo = p[0], url = p.length > 1 ? p[1] : "/";
            Map<String, String> testate = new HashMap<>();
            for (String h; (h = leggiRiga(in)) != null && !h.isEmpty(); ) {
                int i = h.indexOf(':');
                if (i > 0) testate.put(h.substring(0, i).trim().toLowerCase(), h.substring(i + 1).trim());
            }
            String percorso = url, query = "";
            int q = url.indexOf('?');
            if (q >= 0) { percorso = url.substring(0, q); query = url.substring(q + 1); }

            if (metodo.equals("GET") && (percorso.equals("/") || percorso.equals("/index.html"))) {
                byte[] pagina = leggiTutto(assets.open("index.html"));
                rispondi(out, 200, "text/html; charset=utf-8", pagina); s.close();
            } else if (metodo.equals("GET") && percorso.startsWith("/suoni/")) {
                String nome = percorso.substring(7);
                String tipo = nome.endsWith(".ogg") ? "audio/ogg" : nome.endsWith(".mp3") ? "audio/mpeg" : nome.endsWith(".m4a") ? "audio/mp4" : null;
                if (tipo == null || !nome.matches("[A-Za-z0-9_.-]+")) { rispondi(out, 404, "text/plain", new byte[0]); }
                else {
                    try { rispondi(out, 200, tipo, leggiTutto(assets.open("suoni/" + nome))); }
                    catch (IOException e) { rispondi(out, 404, "text/plain", new byte[0]); }
                }
                s.close();
            } else if (percorso.equals("/api/info")) {
                JSONObject o = new JSONObject();
                o.put("app", "tavolo-gdr"); o.put("ruolo", locale(s) ? "master" : "tablet"); o.put("porta", PORTA);
                o.put("indirizzi", new JSONArray(indirizziRete()));
                rispondi(out, 200, "application/json", o.toString().getBytes(StandardCharsets.UTF_8)); s.close();
            } else if (percorso.equals("/api/eventi")) {
                String id = parametro(query, "id"); if (id == null) id = String.valueOf(Math.random());
                out.write(("HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nCache-Control: no-store\r\n" +
                        "Connection: keep-alive\r\nAccess-Control-Allow-Origin: *\r\n\r\nretry: 2000\n\n").getBytes(StandardCharsets.UTF_8));
                out.flush();
                Cliente c = new Cliente(out, !locale(s));
                clienti.put(id, c);
                JSONObject stato;
                synchronized (this) { stato = ultimoStato; }
                if (stato != null) {
                    JSONObject m = new JSONObject(); m.put("tipo", "stato"); m.put("da", "server"); m.put("dati", stato);
                    scrivi(c, "data: " + m + "\n\n");
                }
                contaTablet();
                // la connessione resta aperta finché il dispositivo non la chiude
                try { while (in.read() >= 0) { /* niente da leggere */ } } catch (IOException ignored) {}
                clienti.remove(id); contaTablet(); s.close();
            } else if (metodo.equals("POST") && percorso.equals("/api/stato")) {
                int n = 0;
                try { n = Integer.parseInt(testate.getOrDefault("content-length", "0")); } catch (NumberFormatException ignored) {}
                if (n <= 0 || n > 20_000_000) { rispondi(out, 400, "text/plain", new byte[0]); s.close(); return; }
                byte[] corpo = new byte[n];
                for (int letti = 0; letti < n; ) { int r = in.read(corpo, letti, n - letti); if (r < 0) break; letti += r; }
                try { ricevi(new JSONObject(new String(corpo, StandardCharsets.UTF_8))); rispondi(out, 204, null, null); }
                catch (Exception e) { rispondi(out, 400, "text/plain", new byte[0]); }
                s.close();
            } else if (percorso.equals("/api/pacchetti") && metodo.equals("GET")) {
                rispondi(out, 200, "application/json", elencoPacchetti().getBytes(StandardCharsets.UTF_8)); s.close();
            } else if (percorso.startsWith("/api/pacchetti/") && metodo.equals("GET")) {
                java.io.File f = new java.io.File(cartellaPacchetti, idPacchetto(java.net.URLDecoder.decode(percorso.substring(15), "UTF-8")) + ".json");
                if (!f.exists()) rispondi(out, 404, "text/plain", new byte[0]);
                else rispondi(out, 200, "application/json", leggiTutto(new java.io.FileInputStream(f)));
                s.close();
            } else if (percorso.startsWith("/api/pacchetti") && locale(s) && metodo.equals("DELETE")) {
                // solo il Master (questo tablet) aggiunge o toglie pacchetti
                String id = idPacchetto(java.net.URLDecoder.decode(percorso.length() > 15 ? percorso.substring(15) : "", "UTF-8"));
                new java.io.File(cartellaPacchetti, id + ".json").delete();
                new java.io.File(cartellaPacchetti, id + ".meta").delete();
                scriviATutti("data: {\"tipo\":\"pacchetti\"}\n\n", null);
                rispondi(out, 204, null, null); s.close();
            } else if (percorso.equals("/api/pacchetti") && locale(s) && metodo.equals("POST")) {
                int n = 0;
                try { n = Integer.parseInt(testate.getOrDefault("content-length", "0")); } catch (NumberFormatException ignored) {}
                if (n <= 0 || n > 300_000_000) { rispondi(out, 400, "text/plain", new byte[0]); s.close(); return; }
                byte[] corpo = new byte[n];
                for (int letti = 0; letti < n; ) { int r = in.read(corpo, letti, n - letti); if (r < 0) break; letti += r; }
                try {
                    String testo = new String(corpo, StandardCharsets.UTF_8);
                    JSONObject pac = new JSONObject(testo);
                    if (!"pacchetto".equals(pac.optString("vaelgrid"))) throw new Exception("non è un pacchetto");
                    String id = idPacchetto(pac.optString("nome"));
                    cartellaPacchetti.mkdirs();
                    scriviFile(new java.io.File(cartellaPacchetti, id + ".json"), corpo);
                    JSONObject meta = new JSONObject();
                    meta.put("nome", pac.optString("nome")); meta.put("crediti", pac.optString("crediti")); meta.put("link", pac.optString("link"));
                    scriviFile(new java.io.File(cartellaPacchetti, id + ".meta"), meta.toString().getBytes(StandardCharsets.UTF_8));
                    scriviATutti("data: {\"tipo\":\"pacchetti\"}\n\n", null);
                    rispondi(out, 200, "application/json", ("{\"id\":" + JSONObject.quote(id) + "}").getBytes(StandardCharsets.UTF_8));
                } catch (Exception e) { rispondi(out, 400, "text/plain", new byte[0]); }
                s.close();
            } else { rispondi(out, 404, "text/plain", new byte[0]); s.close(); }
        } catch (Exception e) { try { s.close(); } catch (IOException ignored) {} }
    }

    /** Stessa logica di main.js: la partita "ufficiale" è quella del Master; dai dispositivi arrivano solo gli spostamenti dei PG. */
    private void ricevi(JSONObject m) throws Exception {
        String da = m.optString("da"), ruolo = m.optString("ruolo");
        boolean master = ruolo.equals("master");
        JSONObject inoltro = new JSONObject();
        if (m.has("pedine") && !m.has("dati")) {
            JSONArray pedine = m.getJSONArray("pedine");
            synchronized (this) {
                if (ultimoStato != null) {
                    if (master) { ultimoStato.put("tokens", pedine); if (m.has("nextId")) ultimoStato.put("nextId", m.get("nextId")); }
                    else aggiornaPg(pedine);
                }
            }
            inoltro.put("tipo", "pedine"); inoltro.put("da", da); inoltro.put("pedine", pedine);
            if (m.has("nextId")) inoltro.put("nextId", m.get("nextId"));
        } else {
            JSONObject dati = m.getJSONObject("dati");
            synchronized (this) {
                if (master || ultimoStato == null) ultimoStato = new JSONObject(dati.toString());
                else {
                    aggiornaPg(dati.optJSONArray("tokens"));
                    // zone scoperte: unione, piano per piano
                    JSONArray a = ultimoStato.optJSONArray("rivelate"), b = dati.optJSONArray("rivelate");
                    if (a == null) a = new JSONArray(); if (b == null) b = new JSONArray();
                    JSONArray unione = new JSONArray();
                    for (int i = 0; i < Math.max(a.length(), b.length()); i++) {
                        Set<Object> celle = new HashSet<>();
                        JSONArray x = a.optJSONArray(i), y = b.optJSONArray(i);
                        if (x != null) for (int k = 0; k < x.length(); k++) celle.add(x.get(k));
                        if (y != null) for (int k = 0; k < y.length(); k++) celle.add(y.get(k));
                        unione.put(new JSONArray(celle));
                    }
                    ultimoStato.put("rivelate", unione);
                }
            }
            inoltro.put("tipo", "stato"); inoltro.put("da", da); inoltro.put("dati", dati);
        }
        scriviATutti("data: " + inoltro + "\n\n", da);
    }

    private void aggiornaPg(JSONArray pedine) throws Exception {
        if (pedine == null || ultimoStato == null) return;
        Map<Object, JSONObject> pg = new HashMap<>();
        for (int i = 0; i < pedine.length(); i++) {
            JSONObject t = pedine.getJSONObject(i);
            if ("pg".equals(t.optString("kind"))) pg.put(t.opt("id"), t);
        }
        JSONArray tutti = ultimoStato.optJSONArray("tokens");
        if (tutti == null) return;
        for (int i = 0; i < tutti.length(); i++) {
            JSONObject t = tutti.getJSONObject(i), n = pg.get(t.opt("id"));
            if (n == null) continue;
            t.put("x", n.opt("x")); t.put("y", n.opt("y")); t.put("piano", n.optInt("piano", 0));
        }
    }

    static String idPacchetto(String n) {
        String s = (n == null ? "" : n).toLowerCase().replaceAll("[^a-z0-9]+", "-").replaceAll("^-|-$", "");
        if (s.length() > 60) s = s.substring(0, 60);
        return s.isEmpty() ? "pacchetto" : s;
    }

    private String elencoPacchetti() {
        JSONArray l = new JSONArray();
        java.io.File[] f = cartellaPacchetti.listFiles();
        if (f != null) for (java.io.File x : f) {
            String nome = x.getName();
            if (!nome.endsWith(".json")) continue;
            String id = nome.substring(0, nome.length() - 5);
            JSONObject o;
            try { o = new JSONObject(new String(leggiTutto(new java.io.FileInputStream(new java.io.File(cartellaPacchetti, id + ".meta"))), StandardCharsets.UTF_8)); }
            catch (Exception e) { o = new JSONObject(); try { o.put("nome", id); } catch (Exception ignored) {} }
            try { o.put("id", id); } catch (Exception ignored) {}
            l.put(o);
        }
        return l.toString();
    }

    private static void scriviFile(java.io.File f, byte[] dati) throws IOException {
        try (java.io.FileOutputStream o = new java.io.FileOutputStream(f)) { o.write(dati); }
    }

    private void contaTablet() {
        int n = 0;
        for (Cliente c : clienti.values()) if (c.tablet) n++;
        scriviATutti("data: {\"tipo\":\"tablet\",\"n\":" + n + "}\n\n", null);
    }

    private void scriviATutti(String testo, String tranne) {
        for (Iterator<Map.Entry<String, Cliente>> it = clienti.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<String, Cliente> e = it.next();
            if (e.getKey().equals(tranne)) continue;
            if (!scrivi(e.getValue(), testo)) it.remove();
        }
    }

    private static boolean scrivi(Cliente c, String testo) {
        try { synchronized (c) { c.out.write(testo.getBytes(StandardCharsets.UTF_8)); c.out.flush(); } return true; }
        catch (IOException e) { return false; }
    }

    private static void rispondi(OutputStream out, int codice, String tipo, byte[] corpo) throws IOException {
        String stato = codice == 200 ? "OK" : codice == 204 ? "No Content" : codice == 404 ? "Not Found" : "Bad Request";
        StringBuilder h = new StringBuilder("HTTP/1.1 ").append(codice).append(' ').append(stato).append("\r\n");
        h.append("Cache-Control: no-store\r\nConnection: close\r\n");
        if (tipo != null) h.append("Content-Type: ").append(tipo).append("\r\n");
        h.append("Content-Length: ").append(corpo == null ? 0 : corpo.length).append("\r\n\r\n");
        out.write(h.toString().getBytes(StandardCharsets.UTF_8));
        if (corpo != null) out.write(corpo);
        out.flush();
    }

    private static String leggiRiga(InputStream in) throws IOException {
        ByteArrayOutputStream b = new ByteArrayOutputStream();
        for (int c; (c = in.read()) >= 0; ) {
            if (c == '\n') break;
            if (c != '\r') b.write(c);
            if (b.size() > 16384) break;
        }
        return b.size() == 0 && in.available() < 0 ? null : b.toString("UTF-8");
    }

    private static byte[] leggiTutto(InputStream in) throws IOException {
        try (InputStream i = in) {
            ByteArrayOutputStream b = new ByteArrayOutputStream();
            byte[] buf = new byte[65536];
            for (int n; (n = i.read(buf)) > 0; ) b.write(buf, 0, n);
            return b.toByteArray();
        }
    }

    private static String parametro(String query, String nome) {
        for (String kv : query.split("&")) {
            int i = kv.indexOf('=');
            if (i > 0 && kv.substring(0, i).equals(nome)) {
                try { return java.net.URLDecoder.decode(kv.substring(i + 1), "UTF-8"); } catch (Exception e) { return null; }
            }
        }
        return null;
    }
}
