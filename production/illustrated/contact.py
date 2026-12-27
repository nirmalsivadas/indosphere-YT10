from prepare import *
cuts=sorted(read(edit/'Final_Edit.json')['illustrations'],key=lambda a:a['id'])
labels=['Bay of Bengal','Monk and scholar','Funan','Kutai','Cham carver','Pyu procession','Jayavarman II','Angkor Wat','Bayon','Srivijaya','Nalanda','Borobudur','Prambanan','Chola expedition','Majapahit','Thai Khon','Wayang kulit','Hindu Bali']
args=[];filters=[]
for i,(a,t) in enumerate(zip(cuts,labels)):
 args.extend(['-i',a['file']])
 filters.append(f"[{i}:v]scale=306:544:flags=lanczos,pad=306:598:0:0:color=0x0c292f,drawtext=fontfile='/Windows/Fonts/segoeuib.ttf':text='{i+1:02}    {t}':fontsize=21:fontcolor=0xf4dfaa:x=6:y=557[s{i}]")
filters.append(''.join(f'[s{i}]' for i in range(18))+'xstack=inputs=18:layout='+'|'.join(f'{i%6*330}_{i//6*612}' for i in range(18))+":fill=0x0c292f,pad=2040:2010:42:142:color=0x0c292f,drawtext=fontfile='/Windows/Fonts/georgiab.ttf':text='The Indosphere':fontsize=60:fontcolor=0xffefd2:x=42:y=36,drawtext=fontfile='/Windows/Fonts/segoeuib.ttf':text='SOUTHEAST ASIA     /     18 ORIGINAL ILLUSTRATIONS':fontsize=23:fontcolor=0xd9b976:x=w-tw-48:y=73,drawbox=x=42:y=116:w=1956:h=2:color=0xceae74:t=fill")
sp.run(['ffmpeg','-y','-v','error',*args,'-filter_complex',';'.join(filters),'-frames:v','1','-q:v','2','outputs/Indosphere_Illustrations.jpg'],check=True)
with zipfile.ZipFile('outputs/Indosphere_Artwork.zip','w') as z:
 for a in cuts:z.write(a['file'])
 z.write('outputs/Indosphere_Illustrations.jpg','Indosphere_Illustrations.jpg')
with zipfile.ZipFile('outputs/Indosphere_Artwork.zip') as z:assert z.testzip() is None
