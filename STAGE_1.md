# The Indosphere · Stage 1 review

**1080 × 1920 · 30 fps · 5,355 frames · 178.500 s**

The review movie is delivered separately as Indosphere_Map_Review.mp4. The two source archives share one root folder named indosphere-southeast-asia. Extract the atlas first. Merge the Timeline Media archive into the same parent folder for the pipeline’s registered assets. No existing project or earlier production was modified.

## Open the map project

Open production/geo/Indosphere.qgz in QGIS 3.44 or later. The atlas contains 42 layers, including the relief raster, and 34 spatial bookmarks. Select a bookmark, then turn on the appropriate layers listed in production/shot_list.csv. Keep unrelated date layers switched off. The initial view shows geography, places and trade. The film labels, markers and motion are composed separately to keep them editable.

- production/geo/plates contains 34 base plates and 33 transparent overlays at 1620 × 2840.
- production/geo/scenes.py defines positions, connections, scene labels and the camera. The editable polygons and route classes are GeoJSON files beside the QGIS project. Changes made directly to these files should be saved as a new revision before running atlas.py, which rebuilds those layers from its definitions.
- production/timeline.json and production/shot_list.csv give the shot order and timecodes. The camera is fitted to longitude and latitude in EPSG:4326. The outlines around royal and cultural centres are approximate. Read research/HISTORICAL_DOSSIER.md before using the map for other claims.
- production/sound contains Narration.wav, Score.wav, Effects.wav, Mix.wav, two original Tripartite Struggle Sound reels and the mix decisions. The original MP3 and transcript are in assets and backups. The voice edit uses 30 selected tempo changes and preserves the closing inhalation.
- subtitles contains independent English SRT and ASS cues. The review has the ASS track burned in. Each registered shot in the media archive is silent and has no subtitles. The supplied shot files already contain the map transitions. Use hard joins between them.
- IMAGE_INSERTION_PLAN.md and production/illustration_slots.json identify 15 disabled replacements. There is no Step 2 art or prompt package.
- reports contains the original hashes, timing report, three frame sheets, FFprobe data and QA results. project.json is a validated draft in the existing Universal Video Production Pipeline format. No approval or publishing decision is recorded.

## Editing and rebuilding

From the extracted project root on the Windows workstation, use Python 3.13, NumPy, SciPy, OpenCV, Pillow and FFmpeg with libass. The text uses the Windows Georgia, Cambria and Segoe UI families. The terrain, atlas and geography checks use QGIS's bundled Python. The production scripts were adapted from the Arab–Indian Wars atlas, Chola R6, Tripartite Struggle and Vijayanagara projects.

To remux from the registered clean clips, run the finish command alone after extracting both archives. It prefers any new clips in cache over the registered versions. The master uses a final gain and limiter after the voice-led mix. The pipeline's generic renderer is not the finishing script for this cut.

```powershell
python -X utf8 production/film/finish.py
```

For a full rebuild, use a working copy and run these commands in order. The QGIS batch filename and the bundled world map path in atlas.py match this workstation. The original sources and exported plates are included.

```powershell
$qgisPython = 'C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat'
python -X utf8 production/sound/voice.py
python -X utf8 production/geo/scenes.py
& $qgisPython production/geo/terrain.py
& $qgisPython production/geo/atlas.py --refresh
& $qgisPython production/geo/check.py
python -X utf8 production/film/slots.py
python -X utf8 production/sound/mix.py
python -X utf8 production/film/render.py
python -X utf8 production/film/finish.py
python -X utf8 production/film/verify.py
```

To rebuild selected shots, pass zero-based indices to render.py. Include the preceding shot when its outgoing dissolve needs updating. The existing pipeline is required only to update the asset registry. Run production/film/register.py with the pipeline root as its argument after reviewing the new clips.

## Cartography and sound

Natural Earth relief, ocean and river layers came from the existing Chola Empire project. Its original distribution notes are in production/geo/source. Modern reference boundaries come from the Natural Earth layer shipped with QGIS. The 177.1-second original Sound recording was recut in 12 sections. The 88-second reel supplies waves, wood, wind, courtyard, bell and impact cues. The original ElevenLabs voice is the only speech. This is a private review project.

The atlas has 24 area layers. Three express source traditions, one maritime sphere and one wider claim. The other 19 depict selected cores or clusters. Eighteen shots use a dated regional overlay, including the transitions among the Indian source regions and the phases around Angkor. This count describes map views, not a count of sovereign states. The Angkor urban close-up separately shows changing waterworks and enclosures.

There are 13 distinct commercial routes shown 21 times, 2 military paths, 1 maritime sphere path, 2 claim paths, 2 wind flows and 3 modern migration routes. Nine cultural, ten religious and five writing animations make 24 cultural, religious and script connections on screen. Shared paths are replayed when the narration returns to the same region.

## Verification

The final review was decoded end to end. The pipeline passed size, aspect, cadence, count, duration, sync, black frame, audible signal, peak and decode checks. All 5,355 decoded map samples changed between consecutive frames. The 84 subtitle cues match the spoken transcript after removing direction tags. The decoded stereo mix measured −16.4 LUFS integrated and −1.4 dBTP. The shot list uses 30 fps non-drop-frame timecode. All 38 registered assets were checked against their SHA-256 hashes.
