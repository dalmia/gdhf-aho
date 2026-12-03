# Calibrate @ GDHF 2026: CHW Buddy

Slides for the Calibrate part of "Advancing AI Evaluations for Health in LMICs: Calibrate, Product Cards and AI Benchmarking" (GDHF 2026, Bangkok). 48 slides in the Nudge-talk theme. The running example is CHW Buddy, a chatbot that helps ASHA workers (community health workers in India) care for sick children under 5, in Hindi and English.

`index.html` is self-contained: fonts, images and runtime are bundled in. Open it in a browser (works offline). Arrow keys to move, the yellow button for full screen. Speaker notes are on every slide (`data-speaker-notes`).

## Layout

```
index.html          the deck (bundled, same format as Nudge-talk and gdhf-evaluating-health-ai-for-impact)
deck_data.json      example numbers (made up, kept consistent across slides) and links
assets/             speaker photos (temina.png and shekhar.png are initials placeholders: replace the file with a photo) and generated QR codes
src/build.py        builds index.html
src/ui.py           Calibrate-UI and Claude-window pieces, adapted from calib_ui2.py to draw 1:1 with large text
src/new_slides.py, noora_part2.py, calib_ui.py, calib_ui2.py   copied from gdhf-evaluating-health-ai-for-impact/src
src/shots.py        renders every slide to shots/slide-NN.png (Playwright, 1920x1080)
src/template.html   the deck HTML before bundling (for grepping and review)
```

## Rebuild

```
python3 -I src/build.py                      # writes index.html and src/template.html
python3 -I src/shots.py index.html shots     # optional: screenshots
```

`build.py` reads:
- `../repos/Nudge-talk/index.html` (theme, fonts, runtime and the reused slides) and `../repos/calibrate-ai-commons-talk/index.html` (alignment slides). Paths are set in `REPOS` at the top.
- `deck_data.json`. If `../demo_results.json` exists, any top-level block with the same name (`run_v1`, `demo4`, `models`, ...) overrides the one in `deck_data.json`.
- `../chw-buddy/versions/v1/knowledge_base.md` (or `prompts/`) to get the file:line numbers shown on the "Find the fix with Claude" slide.

To change numbers or links, edit `deck_data.json` (or drop in `demo_results.json`) and rebuild. QR codes are regenerated from `links`.

## Where slides come from

"Nudge N" = Nth section of Nudge-talk. "GDHF J-PAL N" = Nth section of gdhf-evaluating-health-ai-for-impact.

- Reused as is (new notes): 2 (Nudge 5), 25 (Nudge 31), 33 (Nudge 35), 34 (Nudge 36), 39 (Tune until it agrees), 40 (Nudge 40), 44 (Nudge 44), 45 (Nudge 45), 47 (Nudge 47)
- Adapted to CHW Buddy: 3, 4, 8, 9, 10-15, 18-20, 24, 27, 28, 29, 30, 32, 35, 37, 41, 42, 43, 48
- Redesigned: 31 (Claude finds the fix, from Nudge 32)
- New: 1, 5, 6, 7, 16, 17, 21, 22, 23, 26, 36, 38, 46
