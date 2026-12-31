# Reproduction and debugging

Run from the project root in PowerShell using Python 3.11, keystone-engine, Pillow, Unicorn for simulation and xdelta3. The isolated controller uses a local DuckStationAI copy in work/duck with its own desktop, the null audio backend, mute and both volume controls at zero. No BIOS is distributed.

~~~powershell
py -3.11 -X utf8 tools/disc.py
py -3.11 -X utf8 tools/extract.py
py -3.11 -X utf8 tools/extract.py --write
py -3.11 -X utf8 tools/records.py
py -3.11 -X utf8 tools/records.py --write
py -3.11 -X utf8 tools/build.py
py -3.11 -X utf8 tools/build.py --write
py -3.11 -X utf8 tools/verify.py
py -3.11 -X utf8 tools/check_sectors.py
py -3.11 -X utf8 tools/audit.py --write
py -3.11 -X utf8 tools/delta.py --write
~~~

The input is the single Japanese track MODE2/2352, SLPS-02417. No separate revision was identified. Original BIN SHA-256 is 22f0218f75b5e621d462310e7ac7e2087c5dbc3e765da325ee6282916304004a. Use only the original BIN in the root. Keep the source, extracted files, dumps and local controller out of version control. The program reads all 221 NRK.IX entries in order and checks exact NRK.IM reconstruction. It compares 42 expanded overlays to the corresponding uncompressed files. MOVIE.OVR has no raw duplicate. Each leaf is hashed locally. Movie sectors and BGM streams are outside this extractor.

~~~powershell
py -3.11 work/duck/duck.py status
py -3.11 work/duck/duck.py start --debug (Resolve-Path work/output/nrk-en-0.8.0.cue).Path --wait 16500
py -3.11 work/duck/duck.py act --fast wait:3000
py -3.11 work/duck/duck.py act down:280 wait:300 circle wait:3600
py -3.11 work/duck/duck.py debug read 8008f400 16
py -3.11 work/duck/duck.py debug dumpram work/source/session.ram
py -3.11 work/duck/duck.py stop
~~~

Check each frame before advancing. Move the feather to the upper title choice and press Circle. Fast-forward through the storm and snow scene in short bursts. Circle advances waiting bubbles in the icy ruins. Slot 1 is an obsolete 0.1.0 test. Slot 2 is a stalled 0.1.5 test. Never load these to validate a later build.

## Memory notes

- The PS-X EXE loads at 80010000. Its decoder at 80010004 prefetches a little-endian flag word as bit 15 is consumed. The encoder in nrk.py minimizes literal and reference bit cost. Compression preserves PAC and ISO extents. cd.py verifies the original Mode 2 Form 1 EDC and ECC before rebuilding changed sectors.
- Original entry 80012C58 clears BSS from 80082E38 to 8008F360 exclusive. The startup stub at 80082E40 copies the renderer and font out of initially empty storage at 80078060, clears the source and jumps to the original entry. Never hot-write that source after boot. The game reuses it. The overlay starts at 80090000.
- Renderer at 8008F400, font 8008F620, transient tile 8008FF80. These live between BSS and the overlay. That gap appeared unused during the opening. Later overlays, asynchronous activity and real hardware instruction cache behavior have not been verified. The hook at 8006BAC0 delegates normal codes to the full-width hook at 8004F770. This matches 79 Shift-JIS codes and falls through to BIOS B0/51 for other codes. Map drawing at 8006A39C and width scanning via 80058508 use two-byte cells. A Latin run begins with a C0-DA lead and continues with A0-BA. The renderer looks back to the run start and recomputes each letter's advance. Check any new resource for half-width kana conflicts. Item inserts still use four ASCII bytes and need runtime layout tests.
- In 0.1.2 and 0.1.3 the map 21 form started at 801DE9FC. This is an observation, not a permanent address. Each signed dialogue reference targets the two bytes before the string, relative to the reference itself. For example original +20F8 targets +0292 for record 0294. Use a content search on each build.
- NRS opcode 17 uses a halfword count including its header. Commands in track order may play interleaved. The SCENE.OVR length check at file offset 87AC limits each message to 384 bytes. Shift-JIS cutscenes use variable-width Fusion Pixel glyphs in 16-pixel tiles. NPC bubbles use the new proportional renderer. The latter was tested at up to four rows. Scene 08 record 1e38 now spans multiple commands and needs endgame playback testing.
- Private GDB port 24717 supports regs, read, disasm, until and watch. No verified input breakpoint, thread-safe hot reload, script idle flags or injected scene preview yet. Use fresh boots for build testing.
Use `py -3.11 -X utf8 tools/lookup.py a21_form/0294` or search by displayed English words. Add `--ram work/source/session.ram` to locate a matching prefix in a captured dump.

## Additional dependencies and limits

Use a JDK with java and javac on PATH. Set JPSXDEC_JAR to the local jpsxdec v2.1-beta jar. tools/movie.py compiles tools/Caption.java as needed. Install Pillow for timscan.py. Put xdelta3 on PATH. The optional work/duck commands and archived screenshot checks require local files outside the repository. Keep Python assertions enabled. Run the commands in order, with both jobs that populate work/source completed before building.

Run audit.py after verify.py to check the per-ID source hashes against docs/coverage.json. Use --write to save the local extra.json for lookup and the public hash inventory. Review any mismatches before refreshing a baseline. Use tools/timscan.py TITLE.PAC to inspect the original indexed textures. The row coordinates in credits.py are relative to each texture.

* Map bubbles allow 30 letters on each of four lines. Item details allow 32 on each of three. NRS uses proportional advances within 352 pixels. Memory and bonus scripts retain their full-width cell counts. A map substitution can change visible width. No independent in-game measurements for battle or interactive choice boxes yet.
* Game over preserves %s. EXP headings each occupy 20 bytes. Battle help preserves CRLF and uses low bytes F1 and F4 in place of 0A and 0D. The compressed and raw overlay versions must agree.
* Video changes are confined to original STR video sectors. The opening has 518 captioned frames. The trial on frames 275 through 339 produced a 1082519-byte patch. Caption.java trims AC coefficients when needed to fit the available sectors. Inspect fine detail on a TV. Re-run the opening after changing the Java code or the SRT.

## Observed menu drawing

On 0.1.17, enter the icy tunnel, wait for Abel, press Triangle and inspect the small gold mark at x53 y150. The RAM dump contains a POLY_FT4 at 801BA3F4 with XY 53,66, UV 64,64, page 0F and CLUT 0C7F. This maps to the 36 by 39 decorative frame.tim at VRAM 976,64 with palette 1008,49 in STARTIM and STARTUP. There is no separate child name string here. Draw packet addresses vary. For Config, the speed labels are separate UV windows at the ends of nomber.tim. Type shares a row with a separate letter.

GAME offsets 160 through 1B0 use the full-width Fusion Pixel renderer in the post-save prompt. Keep those six strings separate from map encoding. See the playtest report for slot ownership.

## Fusion Pixel checks

Run `py -3.11 tools/simulate_font.py --check` from the project root. Pillow rasterizes the bundled Latin strikes from ../Neorude. Unicorn executes the startup copy and tile routines. The test checks the packed tiles against the source glyphs and samples dark ink at the centers of scanlines in 512 by 384 DuckStation captures. The game displays 224 active lines. The preview uses nearest-neighbor scaling for inspection.

SCENE.OVR and the compressed scene.ovr both call 8008F558 from offset 7BF8. This entry updates the saved advance in the scene routine's stack frame at SP + 1C. The caller sets S1 to four VRAM words at 6280. Each word holds four 4-bit pixels. The next tile can overwrite the preceding tile's blank right margin. The shared KROM entry skips that stack write. Never redirect another caller to the scene entry without checking its frame. Timing, stack use and the scratch tile still need real console testing. The simulator does not model CD timing, load delays or the GPU.

## UI aspect checks

Run `py -3.11 tools/simulate_ui.py` for the 4-bit palette index preview. It shows the generated ink at 512 by 384 display proportions. Background colors are for contrast. Original edge ornaments may share the ink palette index. Compare against actual screens for palette, UV clipping and sprite placement. The separate `tools/simulate_font.py --check` regression uses the archived 0.1.24 samples of the unchanged dialogue code.

UI tiles reserve at least two pixels of horizontal margin. The 10 px strike expands up to 1.72 times the native ink width to compensate for 224 active scanlines displayed at 4:3. The tightest boxes use the 8 px strike. Keep the width limits on the Type label and speed endpoints to avoid other sprites.

## Card lettering in 0.1.27

The VWF branch negates the saved bold request in S3. The tile loop redirects 8006BB48 to 8008F5F0 and skips the duplicate foreground pixel at 8006BB8C for nonpositive values. Negative requests suppress the diagonal shadow. The original caller restores S3. Other packed text requesting bold will also use this treatment. Later overlays and physical hardware remain untested. Run tools/simulate_font.py --check to exercise the foreground and shadow conversion, and tools/simulate_ui.py to check 79 tiles.

## Cutscene line measurement

In 0.1.28, tools/font.py measures NRS dialogue in four-pixel steps using the same advances as the scene hook. The name area remains separate. SCENE +7224 positions the body at 136. The 22-cell setting at +5B20 and the subsequent width reset at +59A8 in both overlay copies gives it 352 pixels, leaving 24 pixels on the right. The line wrapper stays below the exact limit to avoid an automatic extra line and never puts a glyph across the strip switch at +5DD0. It retains authored breaks around page boundaries, speaker changes and empty rows. Other breaks can become spaces to avoid extra scrolling. Wait and speed commands remain in order. The changed line count may affect the timing of auto-advancing scenes.

Run `py -3.11 tools/simulate_layout.py` to check every translated scene against the packed advances. The preview shows the first two Ygg examples. The two original 256-pixel strips still use the same VRAM allocation. The upload routine writes a 16-pixel tile even for a narrow letter. Near the strip boundary the transparent right edge may extend into neighboring VRAM. Later overlays and real hardware still require testing.

### 0.1.31 parchment shading

8006BB50 selects odd indices 3 through 15 by row so OR with shadow index 1 preserves ink. 8006BA54 installs matching colors before DrawSync for ink 0421 and shadow 4210. Other pairs repeat their original foreground across the ramp. The extra MIPS instructions fit the existing startup copy below 8008FF80. No new VRAM or disc allocation. The shared tile routine adds processing per four pixels. Timing and alternate overlay palettes remain unverified on hardware. Run tools/simulate_font.py for palette and tile tests.

### 0.1.33 skill buttons

Check the source rectangles at boot.exe +71F30 and DEMO.OVR +13968 against the ITEMBOX TIMs with tools/simulate_ui.py. The new 15-word rectangles at (832,146) and (880,134) used free VRAM in the sampled menu. Each decompressed TIM grew from 256 to 544 bytes, matching Config. The PAC fits its existing sectors. Unseen overlays and hardware memory use remain untested. Card text bypasses the gradient when S3 is nonzero.
