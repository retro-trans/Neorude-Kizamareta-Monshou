# Neorude: Kizamareta Monshou — translation project

An English fan translation of the Japanese PlayStation game **Neorude: Kizamareta Monshou** (SLPS-02417). *The Engraved Crest* is the working English subtitle. Only the original Japanese disc listed below has been tested.

## Contribute

Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) to help proofread dialogue or test the patch. Later chapters, branching choices and the ending need the most attention. For a bug report, include your build number, location, party members, a screenshot and the steps that led there. Please keep disc images and game scripts out of reports.

## Play it

The [first English release, v0.8.0](https://github.com/retro-trans/Neorude-Kizamareta-Monshou/releases/tag/v0.8.0), uses the verified 0.1.33 game data. It covers the inventoried dialogue, menus, battle help, opening subtitles and selected graphics. You can build it from your own disc using the instructions below.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), refresh the catalog, select Automatic, choose your original BIN and apply Latest to a new file. For manual patching, download [nrk-en-0.8.0.xdelta](https://github.com/retro-trans/Neorude-Kizamareta-Monshou/releases/download/v0.8.0/nrk-en-0.8.0.xdelta) and follow the instructions below.

| Source | Full patch |
| --- | --- |
| Japanese PlayStation disc SLPS-02417, single-track MODE2/2352 BIN and matching CUE | `nrk-en-0.8.0.xdelta` |

Check the original BIN with `Get-FileHash -Algorithm SHA256`. Its SHA-256 must match `22f0218f75b5e621d462310e7ac7e2087c5dbc3e765da325ee6282916304004a`. Apply the delta to the original BIN. This workflow assumes the patch is beside the source file.

```powershell
xdelta3 -d -s "Neorude - Kizamareta Monshou (Japan).bin" nrk-en-0.8.0.xdelta translated.bin
Get-FileHash translated.bin -Algorithm SHA256
```

The translated SHA-256 is `a4bff9e8ab51f50351ca47305e1cb6e54423c6c63be9a5a0eee98895edf66f16`. Copy your CUE and change the filename in its FILE line to `translated.bin`. Open the copied CUE in your emulator. Keep backups of memory cards. An ordinary 0.1.29 save loaded in 0.1.30 and a Snow Maze card save loaded in 0.1.33. Avoid carrying emulator save states between builds.

## Check the translation

After extraction, run `py -3.11 -X utf8 tools/lookup.py scene00/0894` to compare one source record with its English text, ID and control codes. Use a phrase in quotes to search by wording. Run `tools/audit.py --write` after verification to include additional resources in the local lookup index.

## Translate it

Follow the [editing and build guide](docs/debug_tools.md). Put one clean BIN and its matching CUE in the project root with the same filename stem. Install the prerequisites below, then run these PowerShell commands from the root.

```powershell
$env:PYTHONUTF8 = "1"
py -3.11 tools/extract.py --write
py -3.11 tools/records.py --write
# Edit the English values in work/translation/en/*.en.json.
py -3.11 tools/strip_jp.py
py -3.11 tools/build.py --write
py -3.11 tools/verify.py
py -3.11 tools/audit.py --write
py -3.11 tools/delta.py --write
```

The build writes a playable BIN and CUE to `work/output/`. The last command generates a delta, applies it to the original and checks the resulting hash. Keep all source extracts, output files and saves local.

## What is here

| Path | Purpose |
| --- | --- |
| [English files](work/translation/en/) | Dialogue and UI dictionaries plus the opening subtitle track |
| [Glossary](work/glossary/en.json) | Working names and terminology |
| [Tools](tools/) | Disc extraction, text packing, graphics, subtitles and verification |
| [Fonts](tools/fonts/) | Fusion Pixel Latin fonts and their licenses |
| [Coverage](docs/coverage.md) | Record counts, test scope and open review questions |
| [Source manifest](docs/coverage.json) | Source hashes and review batches by record ID |
| [Changelog](docs/CHANGELOG.md) | Build history and fixes |

## Using these tools

Use Python 3.11, a JDK with `java` and `javac` on PATH (tested with JDK 17), [jPSXdec](https://github.com/m35/jpsxdec) 2.1 beta and [xdelta3](https://github.com/jmacd/xdelta) on PATH. Set `JPSXDEC_JAR` to the full path of your JAR or put it in the root as `jpsxdec.jar`.

```powershell
py -3.11 -m pip install Pillow keystone-engine unicorn
```

After extraction, run `py -3.11 tools/simulate_font.py` to test glyphs and `py -3.11 tools/simulate_ui.py` to check menu textures. These checks produce previews in `work/ui/`. See the [technical notes](docs/debug_tools.md) for hardware assumptions and optional emulator checks.

## Do not sell this

Supply your own copy of the game. Noncommercial forks, changes and further translations are welcome with credit. Original code uses PolyForm Noncommercial 1.0.0. Translation text, documentation and released patches use CC BY-NC 4.0. See [license and attribution](LICENSE.md) for exclusions and notices.

## Credits

- **pow** — project lead
- **TakWolf and Fusion Pixel contributors** — [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font)
- **jPSXdec, Keystone, Unicorn, Pillow, DuckStation and xdelta3** — video, rendering, testing and patch tools
- **OpenAI Codex** assisted with translation, tooling and playtesting.
- The [social preview](docs/social-preview.png) uses the Japanese cover from the [Libretro box art collection](https://github.com/libretro-thumbnails/Sony_-_PlayStation/blob/master/Named_Boxarts/Neorude%20-%20Kizamareta%20Monshou%20(Japan).png).

## Status

All 7,979 inventoried records have English entries. Binary verification checked 10,031 occurrences, including duplicate battle help. These counts include blanks, sample records and control commands. Editorial review and human proofreading remain incomplete.

Chapter 1 tests across builds covered the opening, party changes, inventory, combat, defeat, recovery and saves. The 0.1.33 replay verified the Load prompt and skill navigation. Later routes, the final boss, credits playback and physical PlayStation hardware remain unverified. See [coverage notes](docs/coverage.md) and the [changelog](docs/CHANGELOG.md).
