"""Film anchors in WGS84. Each shot starts on a numbered voice cue."""
import json,math
from pathlib import Path as P
root=P(__file__).resolve().parents[2]
cues=json.loads((root/'production/cues.json').read_text('utf8'))
sites={};types={}
for l in """India 77 20 g
Bay_of_Bengal 88 14 w
Andaman_Sea 95.5 10 w
Myanmar 96 20 g
Philippines 123 12 g
Borneo 114 1 g
Sumatra 101 -1 g
Java 110 -7.5 g
Malay_Peninsula 101 5.8 g
Sri_Lanka 80.5 7.4 t
Tamilakam 77.7 10 g
Coromandel 80.3 14 g
Kanchipuram 79.7 12.83 c
Mamallapuram 80.19 12.62 p
Nagapattinam 79.84 10.77 p
Kaveripattinam 79.86 11.14 p
Tamralipti 87.92 22.30 p
Pataliputra 85.15 25.6 c
Nalanda 85.44 25.14 t
Kedah 100.41 5.74 p
Kra 98.6 10.3 p
Thaton 97.37 16.92 p
Halin 95.82 22.47 i
Beikthano 95.38 20.0 i
Sri_Ksetra 95.29 18.81 i
Pagan 94.86 21.17 c
Pegu 96.48 17.34 c
Nakhon_Pathom 100.06 13.82 t
Sambor_Prei_Kuk 105.04 12.87 t
Oc_Eo 105.15 10.25 i
My_Son 108.12 15.76 t
Tra_Kieu 108.24 15.82 c
Kutai 116.72 -0.12 i
Ciaruteun 106.69 -6.53 i
Kota_Kapur 105.81 -2.08 i
Palembang 104.76 -2.99 p
Jambi 103.61 -1.59 p
Barus 98.4 2.02 p
Bangka 106 -2.3 g
Sunda_Strait 105.84 -5.91 w
Malacca_Strait 100.1 3.65 w
Angkor 103.87 13.42 c
Phnom_Kulen 104.11 13.57 t
Hariharalaya 103.97 13.34 c
Angkor_Wat 103.867 13.412 t
Angkor_Thom 103.86 13.445 c
Bayon 103.859 13.441 t
West_Baray 103.795 13.43 w
Tonle_Sap 104.15 12.8 w
Mekong 105.96 13.31 w
Thang_Long 105.85 21.03 c
China 107.6 24.48 g
Vientiane 102.61 17.97 c
Luang_Prabang 102.14 19.88 c
Sukhothai 99.7 17.02 c
Ayutthaya 100.56 14.35 c
Ava 95.98 21.86 c
Bangkok 100.49 13.75 c
Phnom_Penh 104.92 11.56 c
Borobudur 110.204 -7.608 t
Prambanan 110.491 -7.752 t
Merapi 110.45 -7.54 g
Trowulan 112.38 -7.55 c
Kediri 112.01 -7.82 c
Bali 115.23 -8.42 t
Brunei 114.94 4.89 p
Makassar 119.4 -5.14 p
Malacca 102.25 2.20 p
Pasai 97.21 5.12 p
Aceh 95.32 5.55 p
Demak 110.64 -6.89 p
Laguna 121.46 14.30 i
Luzon 121 16.7 g
Manila 120.98 14.59 p
Cebu 123.9 10.31 p
Madras 80.27 13.08 p
Calcutta 88.36 22.57 p
Rangoon 96.16 16.8 p
Penang 100.34 5.41 p
Singapore 103.85 1.29 p
Yogyakarta 110.37 -7.8 t
Funan 105.3 11.4 k
Champa 108.5 14.7 k
Pyu 95.13 21.24 k
Dvaravati 100.17 14.39 k
Chenla 105.07 13.38 k
Pallavas 79.22 12.85 k
Cholas 79.13 10.83 k
Palas 86 24.6 k
Gupta 83 25 k
Srivijaya 104.17 -3.5 k
Tarumanagara 107 -6.86 k
Khmer 104.05 13.87 k
Dai_Viet 105.51 21.53 k
Lan_Xang 102.6 18.87 k
Mataram 110.31 -7.38 k
Majapahit 112.14 -7.76 k
Laos 102.57 18.4 g
Thailand 100.88 15.5 g
Cambodia 104.73 12.8 g
Vietnam 108.34 14.95 g
Malaysia 102.1 4 g
Indonesia 113 -4 g
Bengal 88 23.8 g
Central_Java 110.3 -7.16 g
East_Java 112.6 -7.4 g""".splitlines():
 n,x,y,t=l.split();sites[n]=(float(x),float(y));types[n]=t
aliases={'Kutai':'Kutai · Muara Kaman','Oc_Eo':'Óc Eo','My_Son':'Mỹ Sơn','Dai_Viet':'Đại Việt','Thang_Long':'Thăng Long','Kedah':'Kedah · Bujang Valley','Pagan':'Pagan (Bagan)','Pyu':'Pyu cities','Laguna':'Lumban · Laguna','Pasai':'Samudera Pasai','Gupta':'Gupta heartland','Pegu':'Pegu (Bago)','Kra':'Kra coast','Cholas':'Chola heartland','Pallavas':'Pallava region','Tamralipti':'Tamralipti · Bengal','Palas':'Pala heartland','Srivijaya':'Srivijaya','Ciaruteun':'Ciaruteun stone'}
def name(n):return aliases.get(n,n.replace('_',' '))
R={}
def r(key,kind,path):
 R[key]=(kind,[sites[s] if s in sites else tuple(map(float,s.split(','))) for s in path.split()])
r('east','trade','Kaveripattinam 83,10 89,7 94,6 97,6.5 Kedah')
r('west','trade','Kra 95,12 90,13 84,13.5 Mamallapuram')
r('coast','trade','Tamralipti 89,20 92,16 95,15 97,15 Thaton')
r('sail','trade','Kedah 99.6,4.6 101,2.85 102,2 103.45,1.2 103.98,1.22 104.87,1.23 105.46,-.7 105,-1.95 105.14,-2.4 Palembang')
r('return','trade','Barus 96,1 89,2.5 83,5 81.23,6.11')
r('wind1','wind','84,8 87,10 90,12.6 92,15')
r('wind2','wind','94,14 91,11 87,8.5 84,7')
r('scr1','script','Kanchipuram 87,10 96,9 101,13 Sambor_Prei_Kuk My_Son')
r('scr2','script','Mamallapuram 87,6 97,4 105,0 Palembang Ciaruteun')
r('scr3','script','Kanchipuram 85,16 90,18 Sri_Ksetra Nakhon_Pathom')
r('scr4','script','Ciaruteun 111,-4 Kutai')
r('delta','culture','Oc_Eo 105,11 Sambor_Prei_Kuk 107,14 My_Son')
r('school','religion','Nalanda Tamralipti 91,17 95,16 Thaton')
r('sri','religion','Sri_Lanka 87,8 94,13 Thaton Pagan')
r('mon','religion','Thaton 99,14 Nakhon_Pathom Sukhothai')
r('king','culture','Phnom_Kulen 104,13.45 Hariharalaya Angkor')
r('faith','religion','Sri_Ksetra Beikthano Halin')
r('north','culture','China Thang_Long')
r('epic','culture','Vientiane 101,16 Bangkok Phnom_Penh')
r('ports','sphere','Palembang 105.14,-2.4 105,-1.95 104.43,-1.02 Jambi 104.43,-1.02 105.2,-.4 104.9,1.24 103.96,1.2 103.45,1.21 102,2 101,2.79 99.5,4.2 Kedah')
r('sunda','trade','Palembang 105.14,-2.4 105.81,-3.45 106.5,-5 Sunda_Strait 105,-6.5')
r('jambi','trade','Kota_Kapur 105.1,-2.2 104.94,-1.54 104.4,-1.06 Jambi')
r('bihar','religion','Palembang 105.14,-2.4 105,-1.95 105.46,-.7 105,1.3 103.92,1.19 103.4,1.23 102,2 101,2.72 99.3,4.7 96,6.72 91,12 88.4,19.5 Tamralipti Nalanda')
r('temple','culture','Borobudur 110.34,-7.68 Prambanan')
r('maj1','claim','Trowulan 112.8,-5.8 112,-3 110,-1')
r('maj2','claim','Trowulan 115,-6.4 118,-5.6 Makassar')
r('raid','raid','Nagapattinam 83,10.5 88,9 93.5,8.05 95,7.3 97.5,6.5 Kedah')
r('raid2','raid','97.5,6.5 99.8,4.3 101,2.71 102,2 103.45,1.21 103.97,1.21 104.95,1.28 105.46,-.7 105,-1.95 105.14,-2.4 Palembang')
r('malay','trade','Palembang 105.14,-2.4 105,-1.95 105.46,-.7 105.04,1.47 108.4,4.35 113,6 114.94,5.3 116.2,7.9 118,10 119.6,13.8 120.6,14.48')
r('luzon','script','Ciaruteun 111,-3 118,-1 120,6 Laguna')
r('cham','trade','108.49,15.94 110,15.15 115,13 119.67,14.3 120.6,14.48')
r('malay2','trade','Kedah 99.71,4.57 101,2.8 102,2 103.45,1.2 104.05,1.23 105,1.29 109,4.6 114,5.57 114.94,5.3')
r('faith2','religion','Sri_Lanka 91,7 96,13 Pegu Sukhothai Luang_Prabang')
r('faith3','religion','Sukhothai Ayutthaya Angkor Phnom_Penh')
r('perform','culture','Yogyakarta 106,2 103,10 Bangkok Angkor')
r('islam','trade','Pasai 97.7,5.46 99.35,4.21 101,2.7 Malacca 102.41,1.88 103.45,1.19 104.07,1.2 105.05,1.37 107.35,-1.15 107.4,-4.7 110.4,-6.5 Demak')
r('islam2','trade','Aceh 95.56,5.9 97.4,5.76 99.73,4.1 101.25,2.65 102,2 103.45,1.2 104.03,1.22 105,1.43 109,4.5 114,5.55 114.94,5.3')
r('islam3','trade','Demak 110.42,-6.6 111,-5.9 114,-5.5 Makassar')
r('christ','religion','Cebu 122,12 Manila')
r('bali','culture','Yogyakarta 112,-8 Bali')
r('m1','migration','Madras 85,10 93.4,8 95,7.3 98,6.64 Penang')
r('m2','migration','Nagapattinam 87,7 94,6.39 97,6.22 99.7,4.2 101,2.7 102,2 103.45,1.21 Singapore')
r('m3','migration','Calcutta 89,19 93,15 96,15 Rangoon')
r('legacy','culture','Kanchipuram 89,10 Bangkok Angkor 109,8 Bali')
S=[]
def shot(c,m,title,date,cam,labels,routes,zones,note,special=''):
 S.append(dict(cue=c,map=m,title=title,date=date,cam=cam,labels=labels.split(),routes=routes.split(),zones=zones.split(),note=note,special=special,start=round(cues[c]['start']*30)))
shot(0,1,'The Indosphere','INDIA  /  SOUTHEAST ASIA',(99,9,60),'India Myanmar Philippines Sumatra Borneo Java','east sail malay','','How India shaped Southeast Asia','open')
shot(4,1,'A sea of exchange','c. 200 BCE – 300 CE',(94,10,46),'India Bengal Bay_of_Bengal Myanmar Malay_Peninsula Sumatra Sri_Lanka','coast east return','','Merchants sailed in both directions')
shot(7,1,'The monsoon crossing','EARLY CENTURIES CE',(89,13,31),'Tamilakam Tamralipti Kaveripattinam Andaman_Sea Kra Kedah Sri_Lanka','east coast wind1 wind2 west','','Summer winds reverse in winter','wind')
shot(10,1,'Ports of the bay','EARLY CENTURIES CE',(90,11,29),'Coromandel Bay_of_Bengal Kaveripattinam Kedah Thaton Barus','east return coast','','Coastal trade and open-water passages')
shot(12,3,'The language of courts','4TH – 8TH CENTURIES',(95,12,54),'Gupta Kanchipuram Mamallapuram My_Son Palembang','scr1 scr2 scr3','Gupta Pallavas','Sanskrit in royal inscriptions','script')
shot(16,2,'The stones of Kutai','c. 4TH – 5TH CENTURIES',(114.4,.6,11),'Borneo Kutai','','Kutai','Seven yūpa record royal offerings','kutai')
shot(19,2,'Delta and coast','c. 4TH – 6TH CENTURIES',(106.1,13.1,10),'Funan Oc_Eo Mekong Champa My_Son','delta','Funan Champa','Funan in the delta  ·  Cham coastal centres')
shot(21,3,'Courts and monasteries','4TH – 11TH CENTURIES',(85,17,25),'Kanchipuram Mamallapuram Nagapattinam Nalanda Tamralipti','school','Pallavas Cholas Palas','Pallava scripts  ·  Chola ports  ·  Pala learning','sources')
shot(24,9,'Monastic journeys','12TH – 15TH CENTURIES',(91,14,30),'Sri_Lanka Thaton Pagan Sukhothai','sri mon','','Theravada lineages across the bay')
shot(25,4,'The Pyu cities','c. 4TH – 9TH CENTURIES',(95.6,20.62,6),'Halin Beikthano Sri_Ksetra','faith','Pyu','Buddhist centres of the Irrawaddy valley')
shot(27,9,'Anawrahta’s Pagan','11TH CENTURY',(96.3,19.6,8.5),'Pagan Thaton Pegu','','Pagan','Royal patronage of Theravada Buddhism')
shot(29,4,'Mon Buddhist art','6TH – 9TH CENTURIES',(102.6,14.7,11.7),'Dvaravati Nakhon_Pathom Chenla Sambor_Prei_Kuk Oc_Eo','mon','Dvaravati Chenla','Mon centres and early Khmer courts')
shot(30,5,'The rise of Angkor','c. 802  /  JAYAVARMAN II',(104.65,13.22,3.7),'Phnom_Kulen Hariharalaya Tonle_Sap Mekong Sambor_Prei_Kuk','king','Kulen','802 is a traditional foundation date','kulen')
shot(34,5,'Angkor Wat','12TH – 13TH CENTURIES',(103.889,13.416,.37),'West_Baray Angkor_Wat Angkor_Thom Bayon','','','Vishnu’s temple later became Buddhist','water')
shot(37,4,'Two traditions in Vietnam','11TH – 13TH CENTURIES',(106.7,18.9,13),'China Dai_Viet Thang_Long Champa My_Son','north','Dai_Viet Champa','The Cham sanctuary of Shiva at Mỹ Sơn')
shot(40,9,'The Ramayana retold','REGIONAL TRADITIONS',(102.63,15.45,11),'Vientiane Bangkok Phnom_Penh Ava','epic','','Local versions of the epic','epics')
shot(43,2,'Writing on stone','4TH – 5TH CENTURIES',(111.7,-3.28,17),'Borneo Kutai Java Tarumanagara Ciaruteun','scr4','Tarumanagara Kutai','Sanskrit evidence in two royal centres')
shot(46,6,'Srivijaya','7TH – 10TH CENTURIES',(102.8,.43,15.6),'Kedah Malacca_Strait Jambi Palembang Sunda_Strait Sumatra Kota_Kapur','ports sunda jambi','Straits','A maritime power anchored in ports')
shot(49,6,'From Sumatra to Nalanda','9TH CENTURY  /  DEVAPALA',(95.4,11.2,35),'Nalanda Tamralipti Kedah Palembang Bay_of_Bengal','bihar','Palas','Five villages supported the monastery')
shot(52,7,'Java’s temple country','8TH – 10TH CENTURIES',(110.37,-7.62,1.24),'Merapi Borobudur Prambanan','temple','Mataram','Sailendra patronage  ·  Buddhist Borobudur','java')
shot(54,7,'Majapahit','1293 – 15TH CENTURY',(112.8,-4.9,18),'Trowulan Kediri Bali Makassar Borneo','maj1 maj2','Majapahit Claims','Court claims extended beyond the core','maj')
shot(55,8,'The Chola expedition','1025  /  RAJENDRA CHOLA I',(92,6,34),'Cholas Nagapattinam Bay_of_Bengal Kedah Palembang Sumatra','raid raid2','Cholas','Port raids  ·  The fleet’s course is uncertain')
shot(58,11,'Luzon and the Malay world','c. 900 CE',(114,5.9,29),'Luzon Brunei Palembang Malay_Peninsula Java My_Son','malay cham malay2','','Ports linked the islands to the mainland')
shot(59,11,'The Laguna Copperplate','900 CE  /  LUZON',(121.35,14.85,4.6),'Luzon Laguna','','','Kawi script  ·  Old Malay and Sanskrit','laguna')
shot(62,11,'Across the Java Sea','9TH – 10TH CENTURIES',(113.2,5,30),'Laguna Brunei Borneo Java Palembang','luzon malay','','The inscription attests contact, not rule')
shot(64,9,'Theravada networks','14TH – 16TH CENTURIES',(92.5,13.85,33),'Sri_Lanka Pegu Sukhothai Lan_Xang Angkor','faith2 faith3','Sukhothai Lan_Xang','Monks travelled between royal centres')
shot(66,9,'New centres of power','14TH – EARLY 18TH CENTURIES',(101.34,16.9,14),'Ava Pegu Ayutthaya Lan_Xang Phnom_Penh Luang_Prabang','faith3','Ava Ayutthaya Lan_Xang','Burmese, Tai, Lao and Khmer courts')
shot(68,12,'The performing arts','LIVING TRADITIONS',(105,3.3,27),'Yogyakarta Bangkok Angkor','perform','','Stories passed from stage to stage','stage')
shot(72,10,'Muslim trading ports','13TH – EARLY 17TH CENTURIES',(107.3,-.16,32),'Pasai Aceh Malacca Demak Brunei Makassar','islam islam2 islam3','Demak','Coastal courts changed at different times','islam')
shot(73,11,'The Philippines','FROM THE 16TH CENTURY',(122.04,12.5,11),'Manila Cebu Luzon','christ','','Early centres of Christianity')
shot(74,12,'Hindu Bali','16TH CENTURY – PRESENT',(113.66,-8.14,8.2),'Bali East_Java Yogyakarta','bali','','Ritual traditions endure on Bali')
shot(75,12,'Court and stage','MODERN MAINLAND',(102.8,15.49,14),'Bangkok Vientiane Phnom_Penh Myanmar','epic','','Buddhist traditions and royal performance','modern')
shot(78,12,'Indian migration','19TH – 20TH CENTURIES',(91.4,12.1,35),'Madras Calcutta Rangoon Penang Singapore','m1 m2 m3','','Burma  ·  Malaya  ·  Singapore','modern')
shot(81,12,'A shared heritage','SOUTH AND SOUTHEAST ASIA  /  TODAY',(100,9,62),'India Myanmar Philippines Thailand Cambodia Malaysia Indonesia Bali','legacy','','Each society made these traditions its own','modern')
for j,s in enumerate(S):
 s['end']=S[j+1]['start'] if j+1<len(S) else 5355;s['id']='M%02d-%02d'%(s['map'],j+1)
 for n in s['labels']:assert n in sites,n
if __name__=='__main__':
 (root/'production/timeline.json').write_text(json.dumps(S,indent=2,ensure_ascii=False),'utf8')
 print(len(S),sum(len(s['routes']) for s in S))
