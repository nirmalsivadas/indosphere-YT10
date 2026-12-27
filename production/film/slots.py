from pathlib import Path as P
import os,sys,json,csv
root=P(__file__).resolve().parents[2];os.chdir(root)
sys.path.insert(0,str(root/'production/geo'));from scenes import *
def stamp(n):
 sec=n//30;return f'{sec//60:02}:{sec%60:02}:{n%30:02}'
# start/end frames are inclusive / exclusive. Each slot is a disabled overlay.
slots=[
(7,9,'Indian merchants and Southeast Asian sailors','Early centuries CE','Two crews exchanging cargo at the waterline','Track sideways from cargo to faces'),
(10,11,'Buddhist monks and Brahmin scholars','Early centuries CE','Travellers boarding, with manuscripts above the rail','Slow push from the quay'),
(11,12,'Ancient merchant ships','Early centuries CE','Hull in the foreground and a second vessel on the horizon','Rise from the bow toward the horizon'),
(17,19,'Mulavarman’s royal court','c. 4th–5th centuries','Ruler and officiants gathered around a sacrificial post','Ease in along the line of attendants'),
(26,27,'Buddhist monastery in a Pyu city','4th–9th centuries','Monks at a brick shrine, city wall beyond','Drift across the courtyard'),
(34,36,'Angkor Wat construction and royal ceremony','Early 12th century','Causeway, workers and royal party on separate planes','Advance along the central axis'),
(38,39,'Hindu temple rituals at Mỹ Sơn','11th–13th centuries','Worshippers framing a Cham sanctuary','Slow move toward the doorway'),
(48,49,'Merchant market at a Sumatran port','7th–10th centuries','Open-sided stalls, river traffic behind','Track parallel to the jetty'),
(52,53,'Borobudur and Buddhist sculpture','8th–9th centuries','Sculpted terrace wall leading toward stupas','Glide along reliefs'),
(53,54,'Prambanan and Hindu architecture','9th–10th centuries','Central tower above a low temple court','Tilt toward the central tower'),
(56,58,'Chola naval expedition','1025','Fleet off a port, with a distinct horizon line','Follow the leading sail'),
(69,70,'Wayang kulit shadow puppetry','Living Javanese tradition','Puppet and dalang against an illuminated screen','Hold, then follow the moving silhouette'),
(70,72,'Ramayana performance and traditional dance','Living Thai and Khmer traditions','Separate Thai Khon stage and Khmer Sbek Thom screen','Match the gestures across a gentle dissolve'),
(74,75,'Hindu Bali','Contemporary','Offerings in the foreground with a temple court behind','Drift forward past the offerings'),
(78,81,'Indian diaspora and modern connections','19th–20th centuries','Families at a steamship landing with the port beyond','Track disembarkation, then widen')]
data=[]
for j,(i,k,subject,period,comp,move) in enumerate(slots):
 a=round(cues[i]['start']*30);b=round(cues[k-1]['end']*30)
 def scene(f):return next(s['id'] for s in S if s['start']<=f<s['end'])
 data.append(dict(slot='I%02d'%(j+1),start=a,end=b,time=stamp(a)+' – '+stamp(b),scene=scene(a),before=scene(a-1),after=scene(b+1),anchor=' '.join(c['text'] for c in cues[i:k]),subject=subject,period=period,composition=comp,movement=move,enabled=False,media=None))
assert all(a['end']<=b['start'] for a,b in zip(data,data[1:]))
P('production/illustration_slots.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
text="""# The Indosphere · Image insertion plan

The edited voice runs 02:58:15 in 30 fps timecode. Every range below uses minutes, seconds and frames. The first frame is included and the end frame is excluded. The 15 disabled overlay records are in production/illustration_slots.json. Leave the map running below each overlay and the subtitle track above it. An empty media field leaves the full map visible. No illustration media has been created.

Each return uses the underlying map at the exact out frame. Identical map IDs on both sides indicate a continuous shot. For neighbouring inserts, keep at least eight frames of the map at the shared boundary or dissolve directly without extending the cut. Keep the bottom fifth clear.

"""
for d in data:
 text+=f"""## {d['slot']} · {d['subject']}

**{d['time']}** · Frames {d['start']}–{d['end']} · {d['period']}

> {d['anchor']}

{d['composition']}. {d['movement']}.

Map {d['before']} → overlay on {d['scene']} → map {d['after']}.

"""
P('IMAGE_INSERTION_PLAN.md').write_text(text,'utf8')
with open('production/shot_list.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','Start','End','First frame','End exclusive','Title','Period','Map labels','Layers','Paths'])
 for s in S:w.writerow([s['id'],stamp(s['start']),stamp(s['end']),s['start'],s['end'],s['title'],s['date'],', '.join(name(n) for n in s['labels']),', '.join(s['zones']),', '.join(s['routes'])])
