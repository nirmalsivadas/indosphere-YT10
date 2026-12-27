# The Indosphere | Illustrated edition

**Technical result — PASS**  
Indosphere_Illustrated.mp4 · 220,636,876 bytes  
SHA-256  `b950f4ab317237fa275bf2ace12c21ae8ea6e2fb7ecb44bcdf7b46eeb764d817`

## Picture and sound

| Test | Measured result |
|---|---|
| Playback | H.264, yuv420p, 1080 × 1920, 9∶16, 30/1 fps |
| Runtime | 178.500 s on both streams and container. Both start at zero. |
| Frame timing | 5,355 decoded frames. All presentation timestamps match the 30 fps grid within 1 μs. |
| Decode | FFmpeg completed with exit code 0 under -xerror. No interior black frames at 98% area and 10% luma threshold. The last three frame times from 178.400 s fall below the threshold in the original closing fade. Confirmed the same interval in Step 1. |
| Motion | No identical adjacent sampled frames in the picture area. No illustration transition exceeded 24 levels mean absolute frame difference. |
| Master | PCM 24-bit stereo, 48 kHz. 8,568,000 samples per channel. |
| Distribution | AAC stereo, 48 kHz, -16.4 LUFS integrated, -1.3 dBTP. No clipping detected. |
| Synchronisation | 36 windows across the film. Peak correlation lag against narration and master ranged from 0 to 0 samples. |
| Subtitles | 84 unchanged English cues. SRT and ASS text matches, maximum rounding difference 5 ms. All cues are ordered and within the picture. Bright subtitle pixels present at every cue midpoint. |
| Sources | All 38 registered assets match SHA-256. All 34 original map clips are present and retain native frame counts. All 18 PNGs decoded and matched the recorded CRC-32 and byte count. |
| Insert verification | All 18 encoded scenes matched their animated source at midpoint. Lowest picture correlation 0.9942. |

## Edit

The original map timeline plays at normal speed underneath the artwork. Each insert is used once. Map and art blend over 19 frames. Seven close pairs blend directly over 16 frames. The shortest illustration is dominant for 49 frames (1.63 s). The original map boundaries have 12-frame dissolves. Small moving map views accompany Angkor, Java and the expedition.

Foreground depth, camera travel, lamp light, water glints and ship movement are composited from the original stills. Figures stay rigid. The rulers are artistic reconstructions. The mix adds 24 low-level cues from the existing effects reel over the Step 1 mix, using the original mastering chain.

The checks measure alignment to the supplied narration, captions and original footage. They do not independently verify historical likenesses or the transcription by ear.

The companion reports contain full stream metadata, decode log, file hashes and all 18 encoded scene midpoints.
