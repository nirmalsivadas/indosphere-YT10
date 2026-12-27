# The Indosphere | Political map recut

**Technical result — PASS**  
Indosphere_Final.mp4  /  217,902,217 bytes  
SHA-256  `ee50aec14c350489618690f5d389dbf2c6010b8dfc33ebb1400539908c74c440`

## Picture and sound

| Test | Measured result |
|---|---|
| Playback | H.264, yuv420p, 1080 × 1920, 9∶16, 30/1 fps |
| Runtime | 178.500 s on both streams and container. Both start at zero. |
| Frame timing | 5,355 decoded frames. All presentation timestamps match the 30 fps grid within one microsecond. |
| Decode | FFmpeg completed with exit code 0 under -xerror. No interior black frames at 98% area and 10% luma threshold. The last three frame times from 178.400 s fall below the threshold in the original closing fade. Confirmed the same interval in Step 1. |
| Motion | No identical adjacent sampled frames in the picture area. No transition exceeded 14 levels of mean absolute frame difference in the sampled region. |
| Master | PCM 24-bit stereo, 48 kHz. 8,568,000 samples per channel. |
| Distribution | AAC stereo, 48 kHz, -16.4 LUFS integrated, -1.3 dBTP. No clipping detected. |
| Synchronisation | 36 windows across the film. Peak correlation lag against narration and master was 0 samples at most. |
| Subtitles | 84 unchanged English cues. SRT and ASS text matches, maximum rounding difference 5 ms. All cues are ordered and within the picture. Bright subtitle pixels present at every cue midpoint. |
| Sources | All 38 registered assets match SHA-256. All 34 original map clips are present and retain native frame counts. All 20 PNGs decoded and matched the recorded CRC-32 and byte count. |
| Insert verification | All 20 encoded scenes matched their animated source at midpoint. Lowest picture correlation 0.9936. |

## Edit

The picture runs on the original frame clock. The twenty illustrations appear once each. Their camera moves overlap for 36 frames (1.20 seconds) with the surrounding picture. The shortest illustration leads for 103 frames (3.43 s). There are no single-frame cutaways between artworks. The shortest return to a full-width map passage lasts 3.17 s. The 34-frame map dissolves use the last clean outgoing view in place of the previous embedded blend. Two gently moving holds extend the Luzon and Philippines views into the next dissolve. The last fade remains intact.

Five dated political views supplement the original sequence. Four are full-width. The Java view remains alongside the court. The Chola expedition uses the same route and camera with a wider regional overlay. Political extents are interpretations. See Political_sources.md for scope and references.

Foreground depth, camera travel, lamp light, water glints and ship movement are composited from the original stills. Figures stay rigid. The rulers are artistic reconstructions. The mix adds 37 low-level cues from the existing effects reel over the Step 1 mix, using the original mastering chain.

The existing score was raised by 2.3 dB before limiting. Peak frame-to-frame mean absolute difference in the sampled central picture was 10.52 out of 255.

The checks measure alignment to the supplied narration, captions and original footage. They do not independently verify historical likenesses or the transcription by ear.

QGIS 3.44 opened both projects. All 42 source layers and all 71 layers in the extended project resolved, including the 29 new geographic files. The project package uses the companion Indosphere_Timeline_Media.zip for the 38 original assets. The source media archive was extracted and all 38 SHA-256 digests matched the manifest.

The companion reports contain full stream metadata, decode log, file hashes and all 20 encoded scene midpoints.
