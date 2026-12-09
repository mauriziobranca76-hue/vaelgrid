# Vaelgrid

**English** · [Italiano](README.it.md)

An offline battlemap table for tabletop role-playing games. It generates dungeons, caves, castles, taverns and shops, cities and wilderness, with fog of war, doors, tokens and animated lights. The Game Master runs the app on a PC; players see the map on a tablet connected to the same network.

Settings: fantasy (D&D), Legend of the Five Rings, Vampire / World of Darkness, Call of Cthulhu, cyberpunk, gothic sci-fi, Old World (grim fantasy).

## Screenshots

<table>
<tr><td><img src="docs/screenshots/dungeon.jpg" alt="Fantasy dungeon"></td><td><img src="docs/screenshots/taverna.jpg" alt="Tavern at night"></td></tr>
<tr><td align="center">Fantasy dungeon</td><td align="center">Tavern at night</td></tr>
<tr><td><img src="docs/screenshots/vecchio-mondo-notte.jpg" alt="Old World town at night"></td><td><img src="docs/screenshots/cyberpunk-notte.jpg" alt="Cyberpunk district with neon signs"></td></tr>
<tr><td align="center">Old World town at night</td><td align="center">Cyberpunk district with neon signs</td></tr>
<tr><td><img src="docs/screenshots/l5r-citta-imperiale.jpg" alt="Legend of the Five Rings: imperial city"></td><td><img src="docs/screenshots/vulcano.jpg" alt="Volcanic lands with flowing lava"></td></tr>
<tr><td align="center">Legend of the Five Rings: imperial city</td><td align="center">Volcanic lands with flowing lava</td></tr>
</table>

## Download

On the [Releases](../../releases) page you will find:

| File | For |
|---|---|
| `vaelgrid_<version>_amd64.deb` | Linux (Ubuntu, Debian and derivatives) |
| `Vaelgrid-windows.zip` | Windows: extract it and run `Vaelgrid.exe`, no installation needed |
| `Vaelgrid.apk` | Android |

On Linux:

```bash
sudo apt install ./vaelgrid_1.0.0_amd64.deb
```

## Game Master and tablet

1. Start Vaelgrid on the PC: this is the Game Master's view.
2. The panel shows the address for the players, for example `http://192.168.0.10:8790`.
3. On the tablet, connected to the same network, open that address in Chrome.

Tokens, fog and doors update on the tablet while the Game Master plays. The PC must accept connections on port 8790.

You can also open `index.html` directly in a browser to use it on a single device.

## Building

- **Desktop** (Linux and Windows): you need Electron 45 unpacked in `app-desktop/linux/` and `app-desktop/windows/`. Then `bash app-desktop/build.sh` updates the apps and creates the Windows zip; `bash app-desktop/pacchetto-deb.sh` creates the `.deb` in `pacchetti/`.
- **Android**: you need the Android SDK (build-tools and platform 35) and a JDK. `bash app-android/build.sh` creates `app-android/Vaelgrid.apk` without Gradle. On the first run it generates a local signing key, which must not be published.

## Optional art packs

From the panel ("Aggiungi pacchetto grafico…") you can load painted furniture and props by other creators. They are not included here because their licenses do not allow redistribution: the scripts in `risorse/` (`asset_fa.py`, `pacchetto_2mt.py`) build the pack from files you download yourself from the original sites:

- [Forgotten Adventures](https://www.forgotten-adventures.net/), personal use;
- [2-Minute Tabletop](https://2minutetabletop.com/), CC BY-NC 4.0.

## Licenses

Vaelgrid's code is released under the **GNU GPL v3** (see [LICENSE](LICENSE)).

Third-party content included:

- icons from [game-icons.net](https://game-icons.net), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) license; the authors are listed on the app's "Crediti e licenze" (credits) page;
- textures from [ambientCG](https://ambientcg.com) and Screaming Brain Studios, CC0 license.

The desktop apps include [Electron](https://www.electronjs.org/) (MIT license).
