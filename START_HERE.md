# The Indosphere | Political map recut

Extract Indosphere_Recut_Project.zip and Indosphere_Timeline_Media.zip into the same empty parent folder. Both use the folder indosphere-southeast-asia. The second ZIP supplies 38 unchanged media assets. The film itself is a separate file. The older README and STEP_2 notes describe the previous editions.

## Picture edit

The active timeline is production/recut/Indosphere_Edit.json. The accompanying Recut_Cues.csv lists the 20 illustration windows at 30 fps. The first and last listed times are the crossfade centres. The exact animation handles and matte paths are in the JSON. A 36-frame overlap is shared by adjacent illustrations. Map-only boundaries use 34 frames. The underlying 34-shot clock comes from production/timeline.json. Map clips play at native speed. Two short holds with a gentle push extend the Luzon and Philippines views under the transitions to the Laguna inscription and Bali. The date-specific inserts replace portions of the previous atlas on screen. The updated expedition plate replaces the original Chola overlay for that shot.

## Map sources

Open production/geo/Indosphere_Expanded.qgz in QGIS 3.44. The five dated layer groups are off by default. Enable one at a time, use the matching bookmark, and disable present-day points or routes when working with historical areas. Political_sources.md explains how to read the colours. The original Indosphere.qgz is included. The recut's layers, map plates and city positions are in production/geo/periods. The period-specific screen labels are in production/recut/cartography.py. Running periods.py regenerates the additional geodata and map plates from the coordinates in that script. Back up hand edits before running it.

## Render from the project root

Use Python 3.13, NumPy, Pillow, SciPy and OpenCV, FFmpeg with libass and libx264, FFprobe, Georgia and Segoe UI on Windows. The precomputed QGIS plates, new route clip and final WAV are included. Only the three commands below are needed to validate the input, render a fresh export and check it.

```powershell
python -B -X utf8 production/recut/prepare.py
python -B -X utf8 production/recut/render.py
python -B -X utf8 production/recut/verify.py
```

The optional scripts in production/recut include sound.py for the full mix, route.py for the 1025 expedition, contact.py for the artwork ZIP and contact sheet, and pack.py for this project archive. The master uses the original voice, effects and music. The final MP4 includes burned-in English subtitles. The SRT and ASS are provided separately for editing. The source voice and music retain their original permission and use conditions.
