# Vaelgrid

[English](README.md) · **Italiano**

Tavolo di mappe per giochi di ruolo, offline. Genera dungeon, caverne, castelli, locali, città e terre selvagge con nebbia di guerra, porte, pedine e luci animate. Il Master usa l'app sul PC; i giocatori vedono la mappa su un tablet collegato alla stessa rete.

Ambientazioni: fantasy (D&D), Legend of the Five Rings, Vampiri / Mondo di Tenebra, Call of Cthulhu, cyberpunk, fantascienza gotica, Vecchio Mondo.

## Immagini

<table>
<tr><td><img src="docs/screenshots/dungeon.jpg" alt="Dungeon fantasy"></td><td><img src="docs/screenshots/taverna.jpg" alt="Taverna di notte"></td></tr>
<tr><td align="center">Dungeon fantasy</td><td align="center">Taverna di notte</td></tr>
<tr><td><img src="docs/screenshots/vecchio-mondo-notte.jpg" alt="Città del Vecchio Mondo di notte"></td><td><img src="docs/screenshots/cyberpunk-notte.jpg" alt="Quartiere cyberpunk con insegne al neon"></td></tr>
<tr><td align="center">Città del Vecchio Mondo di notte</td><td align="center">Quartiere cyberpunk con insegne al neon</td></tr>
<tr><td><img src="docs/screenshots/l5r-citta-imperiale.jpg" alt="Legend of the Five Rings: città imperiale"></td><td><img src="docs/screenshots/vulcano.jpg" alt="Terre vulcaniche con la lava che scorre"></td></tr>
<tr><td align="center">Legend of the Five Rings: città imperiale</td><td align="center">Terre vulcaniche con la lava che scorre</td></tr>
</table>

## Scaricare

Nella pagina [Releases](../../releases) trovi:

| File | Per |
|---|---|
| `vaelgrid_<versione>_amd64.deb` | Linux (Ubuntu, Debian e derivate) |
| `Vaelgrid-windows.zip` | Windows: estrai e avvia `Vaelgrid.exe`, senza installazione |
| `Vaelgrid.apk` | Android |

Su Linux:

```bash
sudo apt install ./vaelgrid_1.0.0_amd64.deb
```

## Master e tablet

1. Avvia Vaelgrid sul PC: è la vista del Master.
2. Nel pannello compare l'indirizzo per i giocatori, per esempio `http://192.168.0.10:8790`.
3. Sul tablet, collegato alla stessa rete, apri quell'indirizzo in Chrome.

Pedine, nebbia e porte si aggiornano sul tablet mentre il Master gioca. Il PC deve accettare connessioni sulla porta 8790.

Puoi anche aprire `index.html` direttamente nel browser per usarlo su un solo dispositivo.

## Compilare

- **Desktop** (Linux e Windows): serve Electron 45 scompattato in `app-desktop/linux/` e `app-desktop/windows/`. Poi `bash app-desktop/build.sh` aggiorna le app e crea lo zip per Windows; `bash app-desktop/pacchetto-deb.sh` crea il `.deb` in `pacchetti/`.
- **Android**: serve l'Android SDK (build-tools e platform 35) e un JDK. `bash app-android/build.sh` crea `app-android/Vaelgrid.apk` senza Gradle. Al primo avvio genera una chiave di firma locale, che non va pubblicata.

## Pacchetti grafici facoltativi

Dal pannello («Aggiungi pacchetto grafico…») si possono caricare arredi dipinti di altri autori. Non sono inclusi qui perché le loro licenze non permettono di ridistribuirli: gli script in `risorse/` (`asset_fa.py`, `pacchetto_2mt.py`) creano il pacchetto partendo dai file che scarichi tu dai siti originali:

- [Forgotten Adventures](https://www.forgotten-adventures.net/), uso personale;
- [2-Minute Tabletop](https://2minutetabletop.com/), CC BY-NC 4.0.

## Licenze

Il codice di Vaelgrid è rilasciato sotto **GNU GPL v3** (vedi [LICENSE](LICENSE)).

Contenuti di terzi inclusi:

- icone da [game-icons.net](https://game-icons.net), licenza [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/); gli autori sono elencati nella pagina «Crediti e licenze» dell'app;
- texture di [ambientCG](https://ambientcg.com) e Screaming Brain Studios, licenza CC0.

Le app desktop includono [Electron](https://www.electronjs.org/) (licenza MIT).
