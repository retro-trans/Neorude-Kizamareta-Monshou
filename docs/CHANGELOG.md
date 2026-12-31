# Neorude Kizamareta Monshou

## 0.1.0
- Indexed NRK.IX, extracted the PAC archives and implemented the LZ decoder and encoder. The first scene test reached RAM. ASCII rendered as bars. Diagnostic delta only.

## 0.1.1
- Switched the opening to full-width Shift-JIS. Booted through the snow scene into the ruins. Found word splits at the 20-cell wrap.

## 0.1.2
- Rebuilt 12 NRS cutscene resources, preserved event alignment and packed text using minimum bit cost. Split scene08 record 1e38 into multiple engine commands at existing page controls to respect the 384-byte input check.
- Verified clean delta round trip and boot to the first map. The 0.1.2 BIN SHA-256 is 7662272ab7495f2d979a0b338896bf82972f524ca8ca68f2c74894b7465dffc6.

## 0.1.3
- First map 21 insertion. Failed due to relative string references. Diagnostic delta only.

## 0.1.4
- Fixed 307 relative text references. Confirmed the first map conversation and Abel encounter. Long lines exceeded the four-row display.
## 0.1.5
- Implemented proportional map text and updated the two offsets targeting the start of map 21. The original width scan hung on the new lead bytes. A RAM test uncovered a CPU load delay in later tiles. Diagnostic build only.

## 0.1.6
- Extended the map size scan and corrected the load delay. Added original Latin bitmap glyphs, a four-line check, a renderer hook and repeatable verification.
- Verified 512 source records against the rebuilt image, including 13 control-only commands and 27 sample strings. Confirmed map dialogue through Abel on a fresh boot. No physical hardware test.
- Applying the 133699-byte xdelta to the original produced SHA-256 5e419b5137453ec347ff27342d01b3df7e9d6a566529da5922d97d93fd610d67.

## 0.1.7
- Expanded to 19 map files and all 12 catalogued scene files. Added the musical note glyph. Re-extracted 3,094 records. No fresh boot of this intermediate build.
- Applying the 264167-byte xdelta produced SHA-256 77bcd618ff551e5021cb4f85e11590ce899e323fd4ae22358f64ee18fc6f0315.

## 0.1.8
- Added forms 03, 12, 13, 26, 27 and 31. Preserve raw inventory counter codes. Map 31 has no detected direct script references.
- Verified 4248 records in the rebuilt disc. Fresh muted headless boot through New Game to the first map. See work/ui/vwf-018.png. No inventory counter test.
- Applied the 325133-byte xdelta and verified SHA-256 771fb83950f20a53a05ec4d3f71b8e8974e8d027f8c09c2df09f879d841e13c4.

## 0.1.9
- Added forms 24 and 25. Reviewed the cooking reward and the later split variants of the spear manual and town guide. Some older unused-looking rows contain speaker labels or placeholder names. Retained their dialogue without raw speaker markup. Check form 25 indices 47, 127, 181, 185, 199, 250 and 261 in context.
- Verified 5256 records and the 366621-byte delta. Reconstructed SHA-256 9c57160750464bfd9ca37220a84a1db2764983c39a6b614ebade9565a3d328ec. No separate emulator boot.

## 0.1.10
- Added maps 01 and 02. Verified 7178 records across all forms and detected scene commands. Applied 435528-byte delta, SHA-256 0ab8083d0e249464df9147df72dd7f6a7206009b2ec600b1077f06ab05bf4a4a. No separate emulator boot.
## 0.1.11
- Localized iteminfo, screve00 and the two title buttons with their highlight textures. Verified 7559 records and regenerated the modified PACs. Applied 498308-byte delta, SHA-256 4c79295724918f7896a9fcfe6aa8e031c6d91f9da2a3015a007f90d06f8fcf91.
- Fresh headless boot through New Game, Triangle and item selection. Verified title choices and three lines of Harmia information. Inventory buttons still in Japanese.

## 0.1.12
- Extended coverage by 130 overlay strings and five inventory graphics. Patched both storage forms of GAME, BATTLE and DEMO. Load menu worked but left stray pixels. Applied 868153-byte delta, SHA-256 619fc750a8ba8fa1b672b3cea7831c2f5c4afd7c1d28b77df9b10a4c6654972b.
## 0.1.13
- Filled fixed-width memory card text cells and rebuilt the yes and no TIM files. Verified all 7689 records, Continue with empty slot 1, exit prompt and both buttons. Applied 869117-byte delta, SHA-256 f7b0f1aadc438931f2b35bdf57fb5e7067497c3f8729f78cc8b3c0650dcc27b4.

## 0.1.14
- Added 17 timed opening captions, config labels, location buttons and chapter cards in TELOP.PAC. Verified 7689 records. In DuckStation the first caption played and the map loaded. Chapter 1 still used a Japanese copy from the scene archive.
- Applied 8932620-byte delta and matched SHA-256 8f08a69bdb15b501b313c99823a329c52ac419fb0581e439c7dcb525a0cc6d51.

## 0.1.15
- Replaced six additional chapter cards in SCENE, 13 world map labels, eight memory scripts and 20 copies of the battle help. Escaped CR and LF byte values in compressed letter pairs for the line-based help parser.
- Read through the final padded sector of NRK.IM to verify WORLDMAP.PAC. Verified 10011 record occurrences. Applied 9145246-byte delta and matched SHA-256 f5158b3d004da51967df50648ba90d6706018c0bb33ddbf58d6480f282ca445e.

## 0.1.16
- Redrew the title subtitle and Rafau Cave option. Replaced staff roles in four full screens and five nested tiles. Preserved the original spelling of personal names. Added retreat and EXP text in the executable plus ten GAME strings for prompts and party defeat.
- Added tools/audit.py and the source fingerprint manifest. Verified 10031 occurrences from 7979 logical records, 6292 changed sectors. The 9432159-byte patch reconstructed SHA-256 9e0acb806ea9f645d2b6740ac5cf627d07283ea9567b030bc83dc206b7f3d4a9.
- Played from a fresh boot through the first and last opening cues and Chapter 1 in English. The second title line looked too narrow.

## 0.1.17
- Adjusted chapter card proportions. Added Pause in BASETIM and GAMEBASE and the trial end screen in GRAPH00. Checked the map 21 conversation, Pause and resume, Harmia details and config in a muted fresh boot. Speed labels and the Type indicator needed new placement.
- Verified 10031 records and 6349 changed sectors. Applied 9450252-byte patch and matched SHA-256 5f8315e8e520c4012a632056951aa6d2e081d63e2204a7bc53a1baec030238f9.

## 0.1.18
- Placed Fast and Slow inside their separate UV windows in nomber.tim. Moved Type left in type.tim. Verified both fixes in Config. Added raw sector auditing with tools/check_sectors.py.
- Checked all 6349 modified sectors and 10031 text occurrences. Applied 9450259-byte delta to the clean disc. Reconstructed SHA-256 8766dc761ae8c17bda9767c5e71fc5ed720e63f377e15ebd89eeb42dc093a8c7.
- Fresh muted DuckStationAI boot through the ice tunnel and airship crew. Won a battle and checked EXP, bonus and total. In a bat ambush, clicked the question mark, the tray handle and retreat icon. Verified the retreat messages. Ordinary save and reload remain untested.

## 0.1.19
- Playtest B01. Rebuilt the sequential scene name tables for speakers referenced by _a controls. Retained non-speaker track names and block alignment. Ygg fits the seven-cell label area. Added working speaker names to the glossary. Verified scene00/0894 and 0988 on a new boot.
- 10031 occurrences, 6349 changed sectors. Applied the 9450889-byte delta. Reconstructed SHA-256 4874aa1b8bc2b828f907636ab39a4f54f1aba5c75916f705ad55c60c2b289a27.

## 0.1.20
- Playtest B02. Moved the game-over line break to the leader substitution boundary in GAME +02c4. Both overlay copies rebuilt. Intermediate binary check only. Gameplay retest combined with 0.1.21.
- 10031 occurrences, 6349 changed sectors. Applied the 9451018-byte delta. Reconstructed SHA-256 3cfaf61fc3a587353a1f2f6c1d941f2967a51d56c5296aed5bf2d997ef1a3a25.

## 0.1.21
- Playtest B03. Fixed contrast in the five destination name tiles using each texture's palette. Adjusted the shop question on map 21 to fit three lines. Verified Snow Maze after switching tabs, name labels in the opening and the game-over line after losing. Found B04 after the first successful ordinary save.
- 10031 occurrences, 6349 changed sectors. Applied 9451029-byte delta. Reconstructed SHA-256 21522f31053ea2594f8afc7e29b58823a7f118c59a00c6a1474e32d932620ecc.

## 0.1.22
- Playtest B04. Switched six post-save strings in GAME to full-width Shift-JIS and added a matching binary check. Loaded the ordinary 0.1.21 Snow Maze save on 0.1.22. Tested both overwrite responses and the two options after saving. Confirmation and shutdown text now render correctly.
- Verified 10031 text occurrences, 6349 sectors and the 9450988-byte xdelta. Reconstructed SHA-256 5ecf299262169b4e25d5db3d3bb50c5f79680d6c2351e450d049074e2ab3084b.

## 0.1.23
- Replaced the handmade Latin font with Fusion Pixel. The field uses the 10 px face and the KROM hook uses the 12 px face. Rebuilt menu tiles, credit labels and the 518 subtitled frames. Included font licenses in tools/fonts.
- Checked title, movie, Chapter 1, cutscene, map bubbles and item details in muted DuckStation. The 16-pixel scene cells left wide gaps. Captures are in work/ui/fusion-0.1.23.
- Verified 10031 occurrences, 6349 sectors and the 9202456-byte xdelta. Reconstructed SHA-256 bd0e93b0530e2e3a80f19c1a5dda5546b697e897a7cb10f10e8a22244f76884d.

## 0.1.24
- Changed the two SCENE overlay copies to advance in four-pixel steps using the glyph width. Preserved the existing control codes, script timing commands and wrapping. Added a Unicorn renderer simulation and screenshot comparison.
- Compared eight areas from fresh DuckStation captures with simulated output. All 15824 sampled pixels matched. Loaded the existing Snow Maze save, exited the save menu without writing and confirmed the full-width Keep going prompt. See work/ui/fusion-0.1.24. Physical console compatibility and later scenes remain unverified.
- Verified 10031 text occurrences, 6363 changed sectors and the 9229522-byte xdelta. Reconstructed SHA-256 58f07dd78eafe8e305363707d3e3e2bf01dfc4d86149e43a477268291155d8ef.

## 0.1.25
- Replaced the switch between single and double width with individual glyph scaling and measured fit. Updated Config, inventory, destinations, world map, chapter cards, pause, title and credit labels. No changes to executable code or disc layout in this revision.
- Reviewed the 200 archived playtest captures and simulated 77 UI tiles. A fresh muted DuckStation boot loaded the existing Snow Maze save. Verified the title, inventory, normal and battle controls and the brick Type A screen. Screenshots and the tile preview are in work/ui/fusion-0.1.25.
- Checked 10031 translated occurrences and 6363 changed sectors. Applied the 9229590-byte xdelta and matched SHA-256 5ee4b49b7eb03ef572d9288e91281c5a6e56e295fcf5cce8f717153ab019e11a.

## 0.1.26
- Replayed 0.1.25 on the isolated emulator. Replaced narrow Exit graphics in CONFIG and CARDVIEW, kept the gold border and removed the extra vertical stroke on Yes and No. Disabled bold on proportional tiles. The card menu still drew a pale duplicate shadow on prompts. See B05 through B07 in the gallery.
- Verified 10031 text occurrences and 6362 changed sectors. Applied 9229546-byte xdelta. Reconstructed SHA-256 26266fc8cb70e78cd2a2d4ad62fcab97932fd49e4cb6f5107c25f62e7b9b45b7.

## 0.1.27
- Suppressed the extra shadow on proportional text when the caller requests bold. Preserved ordinary field shadows and full-width rendering. Extended the simulation through the 4-bit tile conversion and checked both paths before the GPU upload.
- Verified B05–B07 in DuckStation. Checked 10031 text occurrences and 6362 modified sectors. Applied the 9229607-byte delta and matched SHA-256 7bd13f23cf357a2038f34414252f32c9a54b91ae8293e34339447547b628da60. Gallery now contains 275 frames.

## 0.1.28
- Replaced the 20-character cutscene wrapper with a pixel-based layout in tools/font.py. Kept letters on one side of the 256-pixel texture boundary and retained explicit page and speaker changes. B08 now fits on two rows. Replay revealed a second width setting which broke a word in 092c (B09).
- Verified 10031 text occurrences, 6363 sectors and the 9229453-byte delta. Reconstructed SHA-256 e8aa86c74074ac9ceabcd9f29a4cd7acfbcc8cf813703b52f6f9941d7c78c624.

## 0.1.29
- Set the scene width to 22 cells in both initialization and the later width setter. Added a regression check for both instructions in tools/simulate_layout.py. The new layout uses 420 nonempty lines across 253 records, down from 577, with 108 records reflowed. The longest line uses 348 pixels. Text, font size and speaker placement are unchanged.
- Fresh 0.1.29 boot verified both opening examples against the simulation. Zero mismatches in 12864 sampled pixels. Verified 10031 occurrences, 6363 changed sectors and 9229504-byte delta. Reconstructed SHA-256 53517b8aa734a24efe29fba87b1438bed7e822e77cf03d0f6b6e896a2ccd0a3b.

## 0.1.30
- Fixed overlapping Config warnings for missing Confirm and missing Open Window or Inventory by switching their backgrounds to existing opaque palette entries. No font or renderer changes.
- Verified both warnings, dismissal, normal exit and loading a 0.1.29 card save in DuckStation. Playtest report (local archive at `../work/playtests/neorude-20261230-1717/report.md`) covers 121 fresh captures across both builds.
- Verified 10031 text occurrences, 6363 changed sectors and the 9229509-byte delta. Reconstructed SHA-256 16a7a44c85e1dfe337eeeb0f2336990295c704d7ade7e4859651053e10b8edb3.

## 0.1.31
- Adapted Getter Robo Daikessen's row shading to parchment dialogue. Fusion Pixel now shades from dark brown to near black with a lighter warm diagonal shadow. Preserved glyph shapes, spacing and the original colors for other palette pairs.
- Comparison gallery (local archive at `../work/playtests/shading-20261230-1842/index.html`) covers the rescue and four-line request. Verified 14336 VRAM texels, 10031 text occurrences, 6363 changed sectors and the 9229674-byte delta. Reconstructed SHA-256 4dae9eb688e61066efbd366e06585b45f9269d9399171ee468a481ec9a2a2bc4.

## 0.1.32
- Diagnostic build. Restored Load prompt ink at palette index 15 for the card renderer (B12). Widened Next and Prev to 60x16 and moved their TIMs within the existing texture page (B13). DuckStation showed stripes on both buttons because the game retained separate UV tables. Do not use this build for play.
- Verified 10031 occurrences and 6363 sectors. Reconstructed SHA-256 6a5dae83fc819665fd4eee79b9d01f65c500d3061ddd03c512ab8488016c7195.

## 0.1.33
- Corrected the skill button UV tables in boot and DEMO. Next and Prev now use the same 60x16 Fusion Pixel rendering as Config and Back. Added texture bounds, mask, UV and palette regression tests. Verified Load, Next, Prev and Back in DuckStation (local archive at `../work/playtests/skill-buttons-032/index.html`).
- Verified 10031 occurrences, 6364 sectors and a 9229962-byte delta. Reconstructed SHA-256 a4bff9e8ab51f50351ca47305e1cb6e54423c6c63be9a5a0eee98895edf66f16.

## 0.8.0
- First public English patch for the original Japanese PlayStation disc SLPS-02417. Same translated BIN as the tested 0.1.33 build. No earlier public version or upgrade patch.
- Includes a portable build workflow, source lookup and verification tools. Editorial review, later routes and real hardware testing remain incomplete.
