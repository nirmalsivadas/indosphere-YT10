"""Full final-stream tests. Run after render.py."""
from render import *
from scipy.signal import correlate
from scipy.io import wavfile
import time
p=P('outputs/Indosphere_Illustrated.mp4')
diff=verify()
import_pngs([])
probe_data=probe(p);v,a=probe_data['streams']
P('reports/Step2_probe.json').write_text(json.dumps(probe_data,indent=2))
assert int(v['nb_frames'])==5355 and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
assert (v['width'],v['height'],v['avg_frame_rate'],v['r_frame_rate'])==(1080,1920,'30/1','30/1')
assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000
assert all(float(x['duration'])==178.5 and float(x['start_time'])==0 for x in (v,a,probe_data['format']))
assert int(a['duration_ts'])==8568000
pts=np.fromstring(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(p)]),sep='\n')
assert len(pts)==5355 and np.max(abs(np.sort(pts)-np.arange(5355)/30))<1e-6
print('Checking full decode',flush=True)
log=sp.run(['ffmpeg','-v','info','-nostats','-xerror','-i',str(p),'-vf','blackdetect=d=0.02:pix_th=0.10:pic_th=0.98','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,capture_output=True).stderr.decode('utf8','replace')
P('reports/Step2_decode.txt').write_text(log,encoding='utf8')
peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',log)[-1])
lufs=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',log)[-1])
print(peak,lufs,flush=True)
assert re.findall(r'black_start:([0-9.]+)',log)==['178.4'] and peak<0
def pcm(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)[:8568000]
sound=pcm(p);voice=pcm('production/sound/Narration.wav');master=pcm(T['audio'])
assert len(sound)==len(voice)==len(master)==8568000
lags=[];corr=[]
for start in range(0,176,5):
 i=start*48000;j=min(i+240000,len(sound));x=sound[i:j]
 for y in [voice[i:j],master[i:j]]:
  z=correlate(x,y,method='fft');lags.append(int(np.argmax(z))-len(y)+1)
  corr.append(float(z.max()/np.sqrt(np.dot(x,x)*np.dot(y,y))))
print('A/V lag min max and correlation',min(lags),max(lags),min(corr),flush=True)
assert max(map(abs,lags))<=2
def sec(t):
 h,m,s=t.split(':');return float(s)+int(m)*60+int(h)*3600
cues=[s.split(',',9) for s in P(T['subtitles']).read_text('utf8').splitlines() if s.startswith('Dialogue:')]
test={round(15*(sec(s[1])+sec(s[2]))):i for i,s in enumerate(cues)}
centers={(c['start']+c['end'])//2:i for i,c in enumerate(cuts)}
assert len(centers)==18
pics=[];deltas=[];seen=set();minwhite=1e9;prior=None;failed=[];mincorr=1
cap=cv.VideoCapture(str(p))
for f in range(5355):
 ok,im=cap.read();assert ok,f
 if f in test:
  whites=int((im[1560:1695,40:-40].min(2)>207).sum())
  minwhite=min(minwhite,whites)
  if whites<80:failed.append(test[f]+1)
  seen.add(test[f])
 if f in centers:
  i=centers[f];expected=art(i,f)[60:1170,65:1015:4];actual=im[60:1170,65:1015:4]
  sim=float(np.corrcoef(expected.flatten(),actual.flatten())[0,1]);mincorr=min(mincorr,sim)
  pics.append(cv.resize(im,(234,416),interpolation=cv.INTER_AREA))
 z=cv.resize(im[310:1380],(190,190),interpolation=cv.INTER_NEAREST)
 if prior is not None:deltas.append(float(cv.absdiff(z,prior).mean()))
 prior=z
assert not cap.read()[0];cap.release()
print('Subtitle missing',failed,'min white',minwhite,'min similarity',mincorr,'min delta',min(deltas),'largest',sorted(enumerate(deltas,1),key=lambda a:-a[1])[:6],flush=True)
cv.imwrite('reports/Illustrated_frames.jpg',np.vstack([np.hstack(pics[i:i+6]) for i in [0,6,12]]),[cv.IMWRITE_JPEG_QUALITY,94])
assert len(seen)==84 and not failed and len(pics)==18 and mincorr>.95 and min(deltas)>0
jumps=[(i,round(deltas[i-1],2)) for i in range(1,5355) if schedule(i) and deltas[i-1]>24]
assert not jumps,jumps
c=[sum(opacity(f,a)>.5 for f in range(5355)) for a in cuts]
assert min(c)>=48
hashes={str(f):sha(f) for f in [p,P(T['audio']),P('production/sound/Narration.wav'),P(T['subtitles']),P('subtitles/English.srt'),P('production/geo/Indosphere.qgz')]+[P(e['file']) for e in cuts]}
P('reports/Step2_checksums.json').write_text(json.dumps(hashes,indent=2))
P('reports/Indosphere_QA.md').write_text(f"""# The Indosphere | Illustrated edition

**Technical result — PASS**  
Indosphere_Illustrated.mp4 · {p.stat().st_size:,} bytes  
SHA-256  `{hashes[str(p)]}`

## Picture and sound

| Test | Measured result |
|---|---|
| Playback | H.264, yuv420p, 1080 × 1920, 9∶16, 30/1 fps |
| Runtime | 178.500 s on both streams and container. Both start at zero. |
| Frame timing | 5,355 decoded frames. All presentation timestamps match the 30 fps grid within 1 μs. |
| Decode | FFmpeg completed with exit code 0 under -xerror. No interior black frames at 98% area and 10% luma threshold. The last three frame times from 178.400 s fall below the threshold in the original closing fade. Confirmed the same interval in Step 1. |
| Motion | No identical adjacent sampled frames in the picture area. No illustration transition exceeded 24 levels mean absolute frame difference. |
| Master | PCM 24-bit stereo, 48 kHz. 8,568,000 samples per channel. |
| Distribution | AAC stereo, 48 kHz, {lufs:.1f} LUFS integrated, {peak:.1f} dBTP. No clipping detected. |
| Synchronisation | 36 windows across the film. Peak correlation lag against narration and master was {max(map(abs,lags))} samples at most. |
| Subtitles | 84 unchanged English cues. SRT and ASS text matches, maximum rounding difference {diff*1000:.0f} ms. All cues are ordered and within the picture. Bright subtitle pixels present at every cue midpoint. |
| Sources | All 38 registered assets match SHA-256. All 34 original map clips are present and retain native frame counts. All 18 PNGs decoded and matched the recorded CRC-32 and byte count. |
| Insert verification | All 18 encoded scenes matched their animated source at midpoint. Lowest picture correlation {mincorr:.4f}. |

## Edit

The original map timeline plays at normal speed underneath the artwork. Each insert is used once. Map and art blend over 19 to 30 frames, with the longest return spanning the transition from Majapahit to the Chola route. Seven close pairs blend directly over 16 frames. The shortest illustration is dominant for {min(c)} frames ({min(c)/30:.2f} s). The original map boundaries have 12-frame dissolves. Moving map insets retain geographic context during the voyage, Kutai, Pyu, Angkor, Java, the expedition, the stage performances and Bali.

Foreground depth, camera travel, lamp light, water glints and ship movement are composited from the original stills. Figures stay rigid. The rulers are artistic reconstructions. The mix adds 24 low-level cues from the existing effects reel over the Step 1 mix, using the original mastering chain.

The checks measure alignment to the supplied narration, captions and original footage. They do not independently verify historical likenesses or the transcription by ear.

The companion reports contain full stream metadata, decode log, file hashes and all 18 encoded scene midpoints.
""",encoding='utf8')
print('PASS',flush=True)
