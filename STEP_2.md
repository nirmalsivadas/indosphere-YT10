# The Indosphere | Illustrated edition

Open `production/illustrated/Final_Edit.json` for the active picture edit. The original 34 map shots are keyed by `production/timeline.json` and `project.json`. Their source paths are relative to the project root. The audio changes and 18 illustrations live in this edition only. Step 1's README and insertion plan describe the map-only edition.

## Restore

Extract `Indosphere_Illustrated_Project.zip` and `Indosphere_Timeline_Media.zip` into the same **empty parent directory**. Both expand to `indosphere-southeast-asia`. The unchanged media archive supplies 38 registered assets, including the 34 clean map clips. Keep the two directory trees together. No offline relinking is needed. The finished MP4 is delivered separately.

The illustration archive, contact sheet, captions, mix and QA report are also available separately. The project includes all 18 unmodified source PNGs, subtitles, sound stems, final WAV, 41 GeoJSON layers, terrain raster, source data and `production/geo/Indosphere.qgz`. Use QGIS to edit the geographic sources. The illustrated render uses the existing exported map footage and does not run QGIS.

## Reproduce the illustrated edition

The production machine used Windows, Python 3.13 with NumPy, SciPy, OpenCV and Pillow, FFmpeg/FFprobe with libass and libx264, and the Segoe UI and Georgia font families. Run these commands in the restored project root. They write only Step 2 outputs and reports. Use a fresh working copy for changes.

```powershell
python -B production/illustrated/prepare.py
python -B production/illustrated/sound.py
python -B production/illustrated/render.py
python -B production/illustrated/verify.py
python -B production/illustrated/contact.py
```

The included mix makes the sound command optional. The underlying narration starts at sample zero. Edit the cue list in `sound.py` to change the added ambience. The exported cue list is `ambience.json`.

## Edit and review

Frame zero is the start. All intervals are half-open. The planned start and end frames in Final_Edit.json remain tied to the spoken phrases. Each fade pair lists the actual frame boundaries of a smooth dissolve, including handles. Neighbouring fades share the same frame range when two illustrations blend directly. Camera travel and depth offsets are measured in output pixels. Foreground paths use a 216 × 384 reference grid. The compositor keeps the registered map shots at 30 fps and burns in the original ASS once. The SRT is an optional sidecar for separate use.

`Source_plan.md` records the original planning stage. `Timeline.json` records the first assembly. Both are historical references. Only `Final_Edit.json` drives the final compositing pass. The companion `Indosphere_Cue_Sheet.csv` gives timecodes in edit order. The Step2 reports and `Indosphere_QA.md` cover the illustrated version. The other inherited reports cover Step 1.

The visual reconstructions convey historical settings. The Nalanda offering is symbolic. The Bayon scene represents the later Buddhist royal setting and does not identify Jayavarman VII as the ruler who converted Angkor Wat. The supplied voice and score retain their existing rights and use conditions.
