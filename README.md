# The Indosphere

A vertical historical documentary on the movement of people, beliefs and ideas between India and Southeast Asia. The illustrated cut runs **2 minutes 58.500 seconds** at 1080 × 1920, 30 fps.

<img src="outputs/Indosphere_Shorts.jpg" alt="The Indosphere cover" width="260">

## Watch the film

Clone or download this repository. From the project folder, run the following command with Python 3.

```shell
python restore.py --video-only
```

Open **outputs/Indosphere_Final.mp4**. The script assembles the file locally and verifies its SHA-256 checksum. The film includes English captions.

## Edit the project

Run `python restore.py` to assemble all 29 large files, including the original map clips, WAV files, terrain and master. The remaining files are ready to use. The script requires no network connection or extra packages. It checks existing files and stops if it finds a modified copy.

- [Edit and render instructions](START_HERE.md)
- [Illustration cue sheet](production/recut/Recut_Cues.csv) and [timeline](production/recut/Indosphere_Edit.json)
- [English SRT](subtitles/English.srt) and [ASS](subtitles/English.ass)
- [20 illustrations](assets/images/chatgpt_generated) and [contact sheet](outputs/Indosphere_Contact_Sheet.jpg)
- [Expanded QGIS project](production/geo/Indosphere_Expanded.qgz) and [political map sources](Political_sources.md)
- [Final technical checks](reports/Indosphere_Recut_QA.md)

The five political views use approximate historical boundaries. Rulers' appearances are artistic reconstructions.

The original map-only production and the first illustrated edition are documented in [Stage 1](STAGE_1.md) and [Step 2](STEP_2.md). Their references to ZIP files describe the original delivery. This checkout includes both sets of source material.
