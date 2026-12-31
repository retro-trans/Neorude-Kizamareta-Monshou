# Neorude – The Engraved Crest

English build 0.8.0 for the Japanese PlayStation disc SLPS-02417. One disc, no additional edition or DLC supplied. The English subtitle and Roman spellings are working choices. Version 0.8.0 is the first public build.

## Playing and rebuilding

Open work/output/nrk-en-0.8.0.cue with the matching BIN beside it. For a clean copy use xdelta3 -d -s original.bin nrk-en-0.8.0.xdelta translated.bin and point a copy of your CUE at translated.bin. Check the original SHA-256 against debug_tools.md first. The build and debugging commands are in debug_tools.md.

Fresh playtest gallery (local archive at `../work/playtests/neorude-20261230-1717/index.html`) and route report (local archive at `../work/playtests/neorude-20261230-1717/report.md`) cover the opening and controller warnings.

Dialogue shading comparison (local archive at `../work/playtests/shading-20261230-1842/index.html`) for 0.1.30 and 0.1.31.

## Text inventory

| Resource | Logical records | Verified occurrences |
|---|---:|---:|
| All 29 map forms | 6925 | 6925 |
| Scene 00 to 11, opcode 17 | 253 | 253 |
| Item and character details | 360 | 360 |
| Item box bonus story | 21 | 21 |
| GAME, BATTLE and DEMO overlays | 140 | 140 |
| Retreat and EXP in the executable | 10 | 10 |
| Eight memory scenes | 162 | 162 |
| Battle help in 20 archives | 108 | 2160 |
| Total | 7979 | 10031 |

Each dictionary key in work/translation/en corresponds to a source record. docs/coverage.json records the resource, ID, source SHA-256 and boundaries of batches of at most 80 records. All listed IDs have English entries. The 10031 count includes the battle help copies and counts each overlay only once after checking both copies. It includes 723 map sample records, 30 blank item fields and control-only scene commands. It is not a count of distinct lines of dialogue. counts.json covers the original four resource categories only. Local records.json and extra.json in work/source contain the source text, offsets and controls. Keep them out of git.

Graphics are counted separately. The asset list includes 98 directly packed TIMs and five more in nested staff roll archives. These cover title options, subtitle, inventory, config, destinations, world map, memory card buttons, chapter cards, pause, a demo end card and credit roles. Japanese staff names are retained because their readings are unverified. The original save metadata at DEMO +077c is retained for card compatibility. Original internal labels, debug menus and camera track names are outside the playable translation. Unidentified graphics among the 5903 indexed TIM files may still contain text. Do not infer total game coverage from the table.

## Movies

| Clip | Review and implementation |
|---|---|
| TECNO.STR | Logo in Latin letters. No speech needing subtitles. Original preserved. |
| NR3_OP.STR | 17 English cues in work/translation/en/NR3_OP.srt. On-screen text, no dialogue track needing transcription. Captions in the lower band on 518 video frames at 15 fps. Original Japanese artwork remains above. |

Checked the first, middle and last two cues and subsequent clearing during playback on 0.1.16. New Game replayed the first cue after an earlier test on 0.1.14. Captions travel with the video frames, including on emulator pause and resume. No separate player or subtitle installation required. Game skip and replay controls have not had a complete test. Video and XA sector comparisons are in verify.py.

## Review status

The extraction, translation, fit checks and binary comparison cover all inventoried IDs. Editorial review remains partial. Keep accuracy, character voice and proofreading as separate checks. The source includes unused-looking variants and provisional names. Review the following in context before release.

- Accuracy and speaker assignment need a route check for the early map 25 drafts at indices 47, 127, 181, 185, 199, 250 and 261. The original explicitly uses undecided names at 1aff and 1c47. The English retains these placeholders. The fallback distinction between named speakers and unknown voices on map 20 also needs live confirmation.
- Check voice and timing at scene00/0894, 092c and 0a32 and the map 21 threat at 1a12 and delivery slogan at 0fc1. Verify names and ancient technology terms against work/glossary/en.json. Recheck any substantive edit against the Japanese.
- Proofread choice direction, punctuation, line breaks and substituted item names on screen. Confirm scene08/1e38 advances through every page. No independent full-script sign-off yet.

## Playtesting and hardware

The isolated, muted DuckStationAI session used fresh boots. Earlier builds exercised the first dialogue, map 21, the item screen and Harmia details, Continue with an empty card and the exit prompt. Build 0.1.16 reached the translated Chapter 1 card from New Game. Captures are in work/ui. The credits were checked as decoded tiles. Build 0.1.18 booted from its own CUE and reached map 21, Config, the airship crew, combat and the EXP screen. Verified an ambush, the help prompt, tray and retreat help and two retreat messages. The later playtest (local archive at `../work/playtests/neorude-20261230-1444/report.md`) reached Dia upstairs in Chapter 1. Confirmed the healing circle and the separate save marker by the upper door. The 0.1.21 save loaded after shutdown on 0.1.22. Confirmed overwrite, post-save prompts, game over and recovery via Continue. The 0.1.22 build fixes the opening speaker labels, defeat text spacing, destination contrast and post-save glyphs. Only the opening speaker examples and the Snow Maze tile were exercised in game. Speaker labels are counted separately from the script dictionaries. Full route coverage, later choices, final boss and credits playback are still unverified.

The track length, ISO file extents, PAC allocation and original audio sectors are preserved. The renderer runs from 8008F400 and uses scratch space in main RAM. Larger decoded forms, relocated pointers, scene paging, the new letter encoding and changing lengths of nested credit packets are possible hardware risks. No physical PlayStation test. Keep a backup of ordinary saves.

## Fusion Pixel

The simulation (local archive at `../work/ui/fusion-0.1.24/simulation.png`) runs the packed font through the MIPS renderer. A fresh boot of 0.1.24 confirmed scene text (local archive at `../work/ui/fusion-0.1.24/ygg.png`) and field bubbles (local archive at `../work/ui/fusion-0.1.24/children.png`). Eight regions matched the simulated ink across 15,824 sampled pixels. The earlier 0.1.23 captures (local archive at `../work/ui/fusion-0.1.23/`) include the title, movie, chapter and inventory. Later scenes, credits playback and physical consoles remain untested.

## UI width adjustments in 0.1.25

Compare the brick Config screen (local archive at `../work/ui/fusion-0.1.25/config-brick.png`), battle bindings (local archive at `../work/ui/fusion-0.1.25/battle-controls.png`), inventory (local archive at `../work/ui/fusion-0.1.25/inventory.png`) and title (local archive at `../work/ui/fusion-0.1.25/title.png`) with the archived playtest. The tile preview (local archive at `../work/ui/fusion-0.1.25/tiles.png`) shows 77 textures with normalized contrast. Later destinations, chapter cards and credits still need in-game checks.

The replay report (local archive at `../work/playtests/neorude-20261230-1444/report.md`) covers the 0.1.25 replay and 0.1.26–27 menu fixes in frames 201–275.

0.1.29 measures cutscene lines in pixels. See gallery frames 278–284 for the before and after comparisons. All 253 records were checked offline. Only the opening was replayed for the layout change.
