import json
TAIL="""Telegram: https://t.me/JatixFounder
Telegram (Maths King): https://t.me/+w1AFz99xQfs5M2U1
Channel: https://www.youtube.com/@Gyagarage

#{tags}

Topic: {topic}"""
def desc(opener,series,klass,teacher,pl,tags,topic):
    s=f"{opener}\n\nSeries: {series}\nClass: {klass}\nTeacher: {teacher}\n\n"
    if pl: s+=f"Poori series playlist me milegi: https://www.youtube.com/playlist?list={pl}\n"
    return s+TAIL.format(tags=tags,topic=topic)

Q=[
 dict(slug='parmar',teacher='Parmar Sir',file='/tmp/gg14/parmar.mp4',seconds=7027.408526,
   title='Gyan Garage | Parmar Sir | Polity - Class 17',
   desc=desc("Parmar Sir ke saath Polity ki class - Constitutional and Non-Constitutional Bodies.","PARMAR'S GK 5.0 TOPPERS BATCH","Polity - Class 17","Parmar Sir","PLTSkWreiIogs","GyanGarage #Polity #ParmarSir #SSC #MPPolice","Constitutional and Non-Constitutional Bodies"),
   playlist='PLTSkWreiIogs',position=17),
 dict(slug='piyush',teacher='Piyush Sir',file='/tmp/gg14/piyush.mp4',seconds=4025.543537,
   title='Gyan Garage | Piyush Sir | Reasoning - Alphabetical Series - Class 1',
   desc=desc("Piyush Sir ke saath Reasoning ki class - Alphabetical Series.","Piyush Sir Reasoning 2026","Reasoning - Alphabetical Series - Class 1","Piyush Sir",None,"GyanGarage #Reasoning #PiyushSir #SSC #MPPolice","Alphabetical Series"),
   playlist='NEW:Alphabetical Series | Reasoning | By Piyush Sir',position=1),
 dict(slug='percentage',teacher='Gagan Pratap',file='/tmp/gg14/percentage.mp4',seconds=4090.222969,
   title='Gyan Garage | Gagan Pratap | Maths - Percentage - Class 2',
   desc=desc("Gagan Pratap ke saath Maths ki class - Percentage - Class 2.","Gagan Pratap Maths - Topic wise","Maths - Percentage - Class 2","Gagan Pratap","PLVC24vyQqBCo","GyanGarage #Maths #GaganPratap #SSC #MPPolice","Percentage"),
   playlist='PLVC24vyQqBCo',position=2),
 dict(slug='cell',teacher='Radhika Maam',file='/tmp/gg14/cell.mp4',seconds=3928.595938,
   title='Gyan Garage | Radhika Maam | Biology - Cell - Class 3',
   desc=desc("Radhika Maam ke saath Biology ki class - Cell - Class 3.","Science Special Foundation Batch","Biology - Cell - Class 3","Radhika Maam","PLDCO5EtchP3Y","GyanGarage #Biology #RadhikaMaam #SSC #MPPolice","Cell Part 3"),
   playlist='PLDCO5EtchP3Y',position=3),
 dict(slug='nimisha',teacher='Nimisha Bansal',file='/tmp/gg14/nimisha.mp4',seconds=3804.098118,
   title='Gyan Garage | Nimisha Bansal | English - Reading Comprehension - Class 2',
   desc=desc("Nimisha Bansal ke saath English ki class - Reading Comprehension - Class 2.","Nimisha Bansal English 2026","English - Reading Comprehension - Class 2","Nimisha Bansal","PLBvLvhOsCCIE","GyanGarage #English #NimishaBansal #SSC #MPPolice","Reading Comprehension 02"),
   playlist='PLBvLvhOsCCIE',position=2),
 dict(slug='rakesh',teacher='Rakesh Sir',file='/tmp/gg14/rakesh.mp4',seconds=2923.672290,
   title='Gyan Garage | Rakesh Sir | Maths - Approximation - Class 1',
   desc=desc("Rakesh Sir ke saath Maths ki class - Approximation - Class 1.","Maths Spl-64 (Pratham 20)","Maths - Approximation - Class 1","Rakesh Sir",None,"GyanGarage #Maths #RakeshSir #SSC #MPPolice","Approximation"),
   playlist='NEW:Approximation | Arithmetic | By Rakesh Sir',position=1),
 dict(slug='mains',teacher='Gagan Pratap',file='/tmp/gg14/mains.mp4',seconds=5848.286145,
   title='Gyan Garage | Gagan Pratap | Maths - 3D Mensuration - Class 2',
   desc=desc("Gagan Pratap Sir ke saath Maths ki class - 3D Mensuration, Class 2 (Mains batch).","Gagan Pratap Maths - 3D Mensuration (Mains)","3D Mensuration - Class 2","Gagan Pratap","PLGK5g-kPku5M","GyanGarage #Maths #3DMensuration #GaganPratap #SSC #Mains","3D Mensuration"),
   playlist='PLGK5g-kPku5M',position=2),
 dict(slug='mathmania',teacher='Maths Mania',file='/tmp/gg14/mathmania.mp4',seconds=6041.822969,
   title='Gyan Garage | Maths Mania | Reasoning - Seating Arrangement - Class 2',
   desc=desc("Maths Mania ke saath Reasoning ki class - Seating Arrangement (Parallel rows, Circular, Square, Triangle).","Maths Mania Reasoning Foundation","Reasoning - Seating Arrangement - Class 2","Maths Mania",None,"GyanGarage #Reasoning #MathsMania #SSC","Seating Arrangement (Parallel rows, Circular, Square, Triangle)"),
   playlist='NEW:Seating Arrangement | Reasoning | By Maths Mania Sir',position=2,
   hold='chapter numbering: source Topic SEATING ARRANGEMENTS covers Linear Arrangement (already uploaded as Linear Arrangement - Class 1) and this class. Needs Jatin: same chapter (Linear = 1, this = 2) or separate chapters (this = Class 1)?'),
]
for q in Q:
    import os
    assert os.path.exists(q['file']), q['file']
json.dump(Q,open('/tmp/gg14/upload.json','w'),ensure_ascii=False,indent=1)
print('entries',len(Q))
for q in Q: print(q['slug'],'|',q['title'],'| pl',q['playlist'],q['position'],'| hold' if q.get('hold') else '')
