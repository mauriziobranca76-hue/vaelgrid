/* ===== SUONI: effetti e ambiente (locale a ogni dispositivo, funziona offline) =====
   Suoni reali: Kenney (CC0), Freesound: SilverIllusionist "Hearthfire (Louder)" e _lynks "Soft Rain Loop" (CC0).
   Servono i file nella cartella suoni/ accanto a index.html (l'app va servita da un server, non aperta come file). */
(()=>{
const KEY="gdrSuoni";
let cfg={amb:"auto",vol:0.6,fx:true};
try{Object.assign(cfg,JSON.parse(localStorage.getItem(KEY)||"{}"));}catch(e){}
const salva=()=>{try{localStorage.setItem(KEY,JSON.stringify(cfg));}catch(e){}};
let C=null,master=null,nbuf=null;const buf={};
const t0=()=>C.currentTime;
function init(){
  if(C)return true;
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
  C=new AC();master=C.createGain();master.gain.value=cfg.vol;master.connect(C.destination);
  nbuf=C.createBuffer(1,C.sampleRate*2,C.sampleRate);const d=nbuf.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  return true;}
function sblocca(){if(!init())return;if(!sblocca.p){sblocca.p=1;setTimeout(precarica,1500);}
  if(C.state!=="running"){const p=C.resume();if(p&&p.then)p.then(aggiornaAmb,()=>{});}
  aggiornaAmb();}
// su tablet/telefono Chrome sblocca l'audio solo dopo un tocco COMPLETATO (touchend/click), non all'inizio del tocco
["pointerup","touchend","click","keydown"].forEach(e=>document.addEventListener(e,sblocca,{passive:true,capture:true}));
document.addEventListener("visibilitychange",()=>{if(!document.hidden)sblocca();});

// --- campioni reali: file separati in suoni/ (caricati solo quando servono, mai dentro index.html) ---
const EST=[".ogg",".mp3",".m4a"],caricando={};let nErr=0,ultimoErr="";
function scarica(n){ // prova le estensioni finche' ne trova una che esiste
  if(caricando[n])return caricando[n];
  const prova=i=>i>=EST.length?Promise.reject():fetch("suoni/"+n+EST[i]).then(r=>r.ok?r.arrayBuffer():prova(i+1)).catch(()=>prova(i+1));
  return caricando[n]=prova(0);}
function decodifica(n,cb){
  if(buf[n])return cb(buf[n]);
  scarica(n).then(ab=>C.decodeAudioData(ab.slice(0),b=>{buf[n]=b;cb(b);},()=>{nErr++;ultimoErr="decodifica "+n;})).catch(()=>{nErr++;ultimoErr="file non trovato: "+n;});}
function precarica(){["metalLatch","metalClick","knifeSlice","doorOpen_1","doorClose_1","creak1","footstep04","footstep05","footstep06","footstep07","footstep08","footstep09"].forEach(n=>{if(C)decodifica(n,()=>{});});}
function reale(n,ritardo=0,g=1,rate=1){if(!cfg.fx||!init())return;
  decodifica(n,b=>{const s=C.createBufferSource();s.buffer=b;s.playbackRate.value=rate;const x=C.createGain();x.gain.value=g;s.connect(x).connect(master);s.start(C.currentTime+ritardo);});}

// --- sintesi ---
function env(g,t,a,d,pk=1){g.gain.cancelScheduledValues(t);g.gain.setValueAtTime(0.0001,t);g.gain.linearRampToValueAtTime(pk,t+a);g.gain.exponentialRampToValueAtTime(0.0001,t+a+d);}
function tone(f,t,dur,type="sine",vol=0.4,f2){const o=C.createOscillator(),g=C.createGain();o.type=type;o.frequency.setValueAtTime(f,t);if(f2)o.frequency.exponentialRampToValueAtTime(f2,t+dur);env(g,t,0.005,dur,vol);o.connect(g).connect(master);o.start(t);o.stop(t+dur+0.05);}
function noise(t,dur,{type="lowpass",f=1000,f2,q=1,vol=0.5,a=0.005}={}){const s=C.createBufferSource();s.buffer=nbuf;s.loop=true;const fl=C.createBiquadFilter();fl.type=type;fl.frequency.setValueAtTime(f,t);fl.Q.value=q;if(f2)fl.frequency.exponentialRampToValueAtTime(f2,t+dur);const g=C.createGain();env(g,t,a,dur,vol);s.connect(fl).connect(g).connect(master);s.start(t);s.stop(t+dur+0.05);}
const FX={
lame(){const t=t0();for(let i=0;i<3;i++){noise(t+i*0.12,0.35,{type:"bandpass",f:1500,f2:6000,q:3,vol:0.4});tone(2200,t+i*0.12,0.3,"sawtooth",0.08,4000);}},
dardi(){const t=t0();for(let i=0;i<4;i++){const x=t+i*0.09+Math.random()*0.04;noise(x,0.18,{type:"bandpass",f:5000,f2:1200,q:2,vol:0.35});tone(160,x+0.15,0.08,"square",0.15,90);}},
crollo(){const t=t0();noise(t,1.8,{f:400,f2:80,vol:0.9,a:0.05});for(let i=0;i<12;i++)noise(t+Math.random()*1.5,0.12,{type:"bandpass",f:300+Math.random()*900,q:2,vol:0.4});tone(50,t,1.5,"sine",0.6,30);},
gas(){noise(t0(),2.2,{type:"highpass",f:3500,f2:1500,vol:0.45,a:0.3});},
botola(){const t=t0();tone(120,t,0.2,"square",0.3,60);tone(900,t+0.15,1.0,"sine",0.25,120);noise(t+1.15,0.3,{f:300,vol:0.8});tone(55,t+1.15,0.4,"sine",0.7,35);},
fuoco(){const t=t0();noise(t,0.15,{type:"highpass",f:2000,vol:0.4});noise(t+0.1,1.6,{f:2500,f2:150,vol:0.9,a:0.03});tone(70,t+0.1,1.2,"sawtooth",0.35,30);}
};
const EFFETTI=["lame","dardi","crollo","gas","botola","fuoco"];

// --- API pubblica ---
const SND=window.SND={
  trappola(){if(!cfg.fx||!init())return;sblocca();reale("metalLatch");const e=EFFETTI[Math.floor(Math.random()*EFFETTI.length)];
    setTimeout(()=>{if(e==="lame")reale("knifeSlice");FX[e]();},150);},
  portaApri(){reale("doorOpen_1");},
  portaPassa(ritardo){reale("doorOpen_1",ritardo,0.8);reale("doorClose_1",ritardo+0.7,0.6);},
  portaChiudi(){reale("doorClose_1");},
  portaChiave(){reale("metalLatch");},
  segreta(){reale("creak1",0,0.8);reale("metalClick",0.25);},
  passi(n=1){n=Math.max(1,Math.min(8,n|0));let u=-1;for(let i=0;i<n;i++){let k;do{k=4+Math.floor(Math.random()*6);}while(k===u);u=k;reale("footstep0"+k,i*0.34,0.5+Math.random()*0.15,0.85+Math.random()*0.2);}},
  tesoro(){reale("handleCoins");}
};

// --- ambiente in loop ---
const AMB={
  vento(){return loopReale("amb_vento",0.8);},
  ventoTenue(){return loopReale("amb_vento",0.45);},
  pioggia(){return loopReale("amb_pioggia",0.9);},
  caverna(){return loopReale("amb_caverna",0.9);},
  cavernaTenue(){return loopReale("amb_caverna",0.55);},
  fuoco(){return loopReale("amb_fuoco",0.9);},
  fuocoTenue(){return loopReale("amb_fuoco",0.3);},
  notte(){return loopReale("amb_notte",0.35);},
  neon(){return mix([["amb_citta",0.9,0,450]]);}, // interni cyberpunk: la citta' ovattata oltre i muri (il vecchio file neon suonava come un clacson)
  mare(){return mix([["amb_mare",0.7]]);},                // porti: onde sulla banchina
  deserto(){return mix([["amb_deserto",0.55]]);},         // vento secco
  palude(){return mix([["amb_palude",0.45]]);},           // rane e grilli
  giardino(){return loopReale("amb_vento",0.45,500);}, // interni giapponesi: solo un filo di vento da fuori
  casa(){return mix([["amb_vento",0.3,0,900]],{extra:{file:"amb_scricchii",vol:0.35,ogni:[25000,70000]}});}, // ticchettio e ogni tanto un legno che scricchiola
  palazzo(){return mix([["amb_vento",0.4,0,700]]);},   // sale grandi: il vento che soffia fuori dalle mura
  magazzino(){return mix([["amb_vento",0.5,0,1400]],{extra:{file:"amb_scricchii",vol:0.3,ogni:[20000,50000]}});}, // vento tra le assi e qualche legno che scricchia
  brusio(){return mix([["amb_brusio",0.55]]);},                          // taverne, locande, bar: gente che parla
  neonBrusio(){return mix([["amb_citta",0.5,0,450],["amb_brusio",0.5]]);},    // bar e locali cyberpunk
  focolare(){return loopReale("amb_fuoco",0.22);},                      // case: un fuoco lontano
  ventoLieve(){return loopReale("amb_vento",0.4);},                    // sale grandi, magazzini, templi: vento fuori
  metropoli(){return mix([["amb_citta",0.85]]);},
  metropoliGiappone(){return mix([["amb_citta",0.6]],{campana:0.22});},
  giappone(){return mix([["amb_cicale",0.5,2200]],{campana:0.3,campanaHp:220});},
  giapponeSera(){return mix([["amb_notte",0.25,1200]],{campana:0.25,campanaHp:220});} // sera: grilli (senza il quartiere con le voci)
};
function nuovo(){const g=C.createGain();g.gain.value=0;g.connect(master);return{g,off:false,s:null,iv:0,fl:[],stop(){clearInterval(this.iv);try{this.s&&this.s.stop();}catch(e){}}};}
function loopRumore(filtri,vol){const a=nuovo();const s=C.createBufferSource();s.buffer=nbuf;s.loop=true;let n=s;filtri.forEach(x=>{const f=C.createBiquadFilter();f.type=x.type;f.frequency.value=x.f;f.Q.value=x.q||1;n.connect(f);n=f;a.fl.push(f);});n.connect(a.g);s.start();a.s=s;a.g.gain.linearRampToValueAtTime(vol,t0()+1);return a;}
// il file del vento e' registrato molto piano (circa 20 volte meno degli altri): lo alzo qui
const AMPLIA={amb_vento:5,amb_orologio:1.5};
function loopReale(nome,vol,hp,lp){vol*=(AMPLIA[nome]||1);const a=nuovo();decodifica(nome,b=>{if(a.off)return;const s=C.createBufferSource();s.buffer=b;s.loop=true;
    let nodo=s;if(hp){const f=C.createBiquadFilter();f.type="highpass";f.frequency.value=hp;f.Q.value=0.7;nodo.connect(f);nodo=f;}
    if(lp){const f2=C.createBiquadFilter();f2.type="lowpass";f2.frequency.value=lp;f2.Q.value=0.7;nodo.connect(f2);nodo=f2;}
    nodo.connect(a.g);s.start();a.s=s;a.g.gain.linearRampToValueAtTime(vol,t0()+1);});return a;}


// piu' loop insieme (e, se richiesto, una campana di tempio ogni tanto)
function mix(strati,opz){const subs=strati.map(x=>loopReale(x[0],x[1],x[2],x[3]));const a={off:false,to:0,
  stop(){clearTimeout(a.to);subs.forEach(x=>x.stop());},
  sfuma(){a.off=true;clearTimeout(a.to);subs.forEach(x=>{x.off=true;try{x.g.gain.cancelScheduledValues(t0());x.g.gain.setValueAtTime(x.g.gain.value,t0());x.g.gain.linearRampToValueAtTime(0,t0()+0.35);}catch(e){}});}};
  if(opz&&opz.campana){const suona=()=>{if(a.off)return;if(cfg.fx||true)decodifica("amb_campana",b=>{if(a.off)return;const s2=C.createBufferSource();s2.buffer=b;const g=C.createGain();g.gain.value=opz.campana;if(opz.campanaHp){const f=C.createBiquadFilter();f.type="highpass";f.frequency.value=opz.campanaHp;s2.connect(f);f.connect(g);}else s2.connect(g);g.connect(master);s2.start();});a.to=setTimeout(suona,40000+Math.random()*50000);};a.to=setTimeout(suona,6000+Math.random()*10000);}
  if(opz&&opz.extra){const e=opz.extra,suona2=()=>{if(a.off)return;decodifica(e.file,b=>{if(a.off)return;const s3=C.createBufferSource();s3.buffer=b;const g=C.createGain();g.gain.value=e.vol;s3.connect(g).connect(master);s3.start();});a.to2=setTimeout(suona2,e.ogni[0]+Math.random()*(e.ogni[1]-e.ogni[0]));};a.to2=setTimeout(suona2,8000+Math.random()*12000);
    const stop0=a.stop,sfuma0=a.sfuma;a.stop=function(){clearTimeout(a.to2);stop0.call(a);};a.sfuma=function(){clearTimeout(a.to2);sfuma0.call(a);};}
  return a;}
let attivo=null,nomeAttivo=null;
const FUOCO=/^(braciere|camino|fuoco|torcia|fiamme|falo|braci)/;
function risolviAuto(){
  try{
    const ora=document.getElementById("ora"),tipo=document.getElementById("tipo"),v=tipo?tipo.value:"",di_notte=!!ora&&ora.value==="notte";
    // dungeon e caverne: gocce e umido (le torce alle pareti non fanno rumore)
    if(/sotterr|cav|grott/i.test(v))return "cavernaTenue";
    const props=(st.map&&st.map.props)||[],dec=(st.map&&st.map.decor)||[];
    // un fuoco vero (camino, braciere, falo') ha la precedenza ovunque
    if(props.some(p=>FUOCO.test(p.type||""))||dec.some(d=>d.type==="luce"&&/^(braciere|camino|fuoco)/.test(d.kind||"")))return "fuoco";
    const gioco=(typeof giocoAttuale==="function")?giocoAttuale():"";
    const interno=/^loc:|edificio/.test(v);
    if(gioco==="cyberpunk"){ // metropoli: traffico lontano, neon che ronzano, macchinari
      if(v==="japantown")return "metropoliGiappone";
      if(v==="deserto")return "deserto";
      if(/tossico/.test(v))return "ventoTenue";
      if(v==="porto")return "mare";
      if(interno)return /bar|discoteca|clinica|capsule/.test(v)?"neonBrusio":"neon";
      return "metropoli";}
    if(gioco==="l5r"){ // Giappone feudale: cicale di giorno, sera nei villaggi, campana nei templi
      if(/deserto|montagna|neve/.test(v))return "ventoTenue";
      if(interno){if(/tempio|santuario/.test(v))return "giappone";if(/dojo|casa_te|casa_r|teatro_no/.test(v))return "giardino";} // gli altri interni usano le regole generali qui sotto
      else{if(/campo_battaglia/.test(v))return "ventoTenue";
        if(v==="porto")return "mare";
        if(v==="deserto")return "deserto";
        return di_notte?"giapponeSera":"giappone";}}
    // interni: mai in silenzio
    if(interno){
      if(/taverna|locanda|sake|casa_te|bar|teatro|mercato|cacciatori|discoteca/.test(v))return "brusio";
      if(/fabbro|officina/.test(v))return "fuoco";
      if(/casa|bottega|lazzaretto|clinica|baracca|capsule/.test(v))return "casa";
      if(/magazzino/.test(v))return "magazzino";
      return "palazzo";}
    if(/vulcano/.test(v))return "fuocoTenue";                                   // terre vulcaniche: crepitio lontano
    if(v==="porto")return "mare";
    if(v==="deserto")return "deserto";
    if(/palude|giungla/.test(v))return "palude";
    if(/montagna|neve|zona_guerra|tossico|citta_alta|japantown|industriale|periferia/.test(v))return "ventoTenue"; // luoghi aperti e battuti dal vento
    if(/esterni|giungla|palude|villaggio|quartiere/.test(v))return di_notte?"notte":"ventoTenue"; // natura e paesi: grilli di notte, vento tra gli alberi di giorno
    // interni (taverna, bottega, castello...): silenzio, a meno che non ci sia un fuoco
    if(di_notte)return "notte";
  }catch(e){}
  return null;}
let attivoPrima=false;
function aggiornaAmb(){
  if(!C||C.state!=="running")return;
  const voluto=cfg.amb==="auto"?risolviAuto():(cfg.amb==="spento"?null:cfg.amb);
  if(voluto===nomeAttivo)return;
  if(attivo&&attivo.sfuma){const a=attivo;a.sfuma();setTimeout(()=>a.stop(),450);attivo=null;}
  else if(attivo){const a=attivo;a.off=true;try{a.g.gain.cancelScheduledValues(t0());a.g.gain.setValueAtTime(a.g.gain.value,t0());a.g.gain.linearRampToValueAtTime(0,t0()+0.35);}catch(e){}setTimeout(()=>a.stop(),450);attivo=null;}
  nomeAttivo=voluto;
  if(voluto&&AMB[voluto]){const v=voluto;setTimeout(()=>{if(nomeAttivo===v&&!attivo)attivo=AMB[v]();},attivoPrima?500:0);}
  attivoPrima=!!voluto||attivoPrima;
  const sp=document.getElementById("sndStato");if(sp)sp.textContent=voluto?("ora: "+voluto):"nessun ambiente";}
setInterval(aggiornaAmb,2000);
SND.scelta=risolviAuto; // utile per controllare quale ambiente sceglie per la mappa corrente

// --- pulsante e pannellino ---
function costruisci(){
  const ref=document.getElementById("btnAnim");if(!ref||document.getElementById("btnSuoni"))return;
  const b=document.createElement("button");b.className="sec";b.id="btnSuoni";b.textContent="🔊 Suoni";
  b.title="Effetti sonori e ambiente (solo su questo dispositivo)";ref.after(b);
  const p=document.createElement("div");p.id="pannelloSuoni";
  p.style.cssText="display:none;position:fixed;right:10px;top:56px;z-index:80;background:#241d14;color:#f2e8d5;border:1px solid #5a4a2a;border-radius:10px;padding:12px 14px;width:240px;font-size:14px;box-shadow:0 6px 24px #0008";
  p.innerHTML='<label style="display:block;margin-bottom:8px">Ambiente<br><select id="sndAmb" style="width:100%;padding:6px"><option value="auto">Automatico</option><option value="vento">Vento</option><option value="pioggia">Pioggia</option><option value="caverna">Caverna (gocce)</option><option value="fuoco">Falò</option><option value="notte">Notte (grilli)</option><option value="metropoli">Metropoli (cyberpunk)</option><option value="neon">Neon</option><option value="mare">Mare (porto)</option><option value="deserto">Deserto</option><option value="palude">Palude (rane)</option><option value="giardino">Vento lieve giapponese</option><option value="brusio">Brusio (taverna)</option><option value="casa">Casa (vento e legno)</option><option value="palazzo">Salone (palazzi)</option><option value="magazzino">Magazzino</option><option value="focolare">Focolare lontano</option><option value="ventoLieve">Vento lieve</option><option value="giappone">Giappone (cicale e campana)</option><option value="giapponeSera">Giappone sera</option><option value="spento">Spento</option></select></label>'
   +'<div id="sndStato" style="opacity:.7;font-size:12px;margin:-4px 0 8px"></div>'
   +'<label style="display:block;margin-bottom:8px">Volume<br><input id="sndVol" type="range" min="0" max="1" step="0.05" style="width:100%"></label>'
   +'<label style="display:block;margin-bottom:8px"><input type="checkbox" id="sndFx"> Effetti (trappole, porte)</label>'
   +'<button class="sec" id="sndProva" style="width:100%">Prova effetto trappola</button>'
   +'<button class="sec" id="sndProva2" style="width:100%;margin-top:6px">Prova suono semplice</button>'
   +'<div id="sndDiag" style="opacity:.75;font-size:11px;margin-top:8px;line-height:1.4"></div>';
  document.body.appendChild(p);
  const $=i=>document.getElementById(i);
  $("sndAmb").value=cfg.amb;$("sndVol").value=cfg.vol;$("sndFx").checked=cfg.fx;
  b.onclick=()=>{sblocca();p.style.display=p.style.display==="none"?"block":"none";};
  $("sndAmb").onchange=e=>{cfg.amb=e.target.value;salva();sblocca();aggiornaAmb();};
  $("sndVol").oninput=e=>{cfg.vol=+e.target.value;salva();if(master)master.gain.value=cfg.vol;};
  $("sndFx").onchange=e=>{cfg.fx=e.target.checked;salva();};
  $("sndProva").onclick=()=>{sblocca();SND.trappola();};
  $("sndProva2").onclick=()=>{const a=new Audio("suoni/metalLatch.ogg");a.volume=cfg.vol;a.play().catch(e=>{nErr++;ultimoErr="audio semplice: "+(e&&e.name);});};
  setInterval(()=>{if(p.style.display==="none")return;const d=$("sndDiag");if(!d)return;
    d.textContent="Audio: "+(C?C.state:"non avviato")+" · suoni pronti: "+Object.keys(buf).length+" · errori: "+nErr+(ultimoErr?" ("+ultimoErr+")":"");},700);
}
costruisci();

// --- aggancio agli eventi dell'app ---
if(typeof provaTrappola==="function"){const orig=provaTrappola;
  provaTrappola=function(t){const r=orig.apply(this,arguments);try{if(st.map.props.some(o=>o.type==="trappola"&&o.x===t.x&&o.y===t.y))SND.trappola();else{const n=window.__passiN;if(n!==0)SND.passi(n||1);}
      // porte attraversate lungo il percorso: un suono per ogni porta, al passo giusto
      const via=window.__via;if(via&&via.length>1)for(let k=1;k<via.length;k++){const d=doorBetween(via[k-1],via[k]);
        if(d&&/^(porta|chiusa|segreta)$/.test(d.type))SND.portaPassa((k-1)*0.34);}
      window.__via=undefined;window.__passiN=undefined;}catch(e){}return r;};}
if(typeof cambiaPorta==="function"){const orig=cambiaPorta;
  cambiaPorta=function(d){const seg=d.type==="segreta",prima=!!d.lock,scop=!!d.scoperta;const r=orig.apply(this,arguments);
    try{if(seg&&!scop&&d.scoperta)SND.segreta();else if(d.lock&&!prima)SND.portaChiave();else if(!d.lock&&prima)SND.portaApri();else SND.portaChiudi();}catch(e){}return r;};}
})();
