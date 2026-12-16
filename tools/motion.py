from build import *
import build
build.folder='60 Packaging'
begin()
put('T20');put('T15',40,1300)
put('T20',0,2600,0,180,[0,1,0],at=[40,1300,0],j=['Concertina',[0,0,1],[-180,0]])
asm('T90','Hinge test pair','Isolated representative joint. Negative drive folds the second panel.')
for id,values in [('T90',[-15,-30,-45,-60,-75,-90,-105,-120,-135,-150,-165,-180,0]),('V200',[5,-5,0])]:
 js=stats[id]['checks']['joint.list']['joints'];steps=[]
 for val in values:
  for j in js:
   steps.extend([cmd('joint.drive',joint=j['name'],value=val,quiet=True),cmd('occurrence.properties',occurrence=j['b'])])
  steps.append(cmd('inspect.interference'))
 rr=run(steps,source=paths[id])
 data=[]
 for c,r in zip(steps,rr):
  if c['command']=='occurrence.properties':
   r=r['total']
  if c['command']=='inspect.interference':
   print(id,'interference',r['count'],len(r['unchecked']),str(r['interferences'])[:300])
  data.append([c,r])
 print(str(data[:2])[:1100])
 (tmp/(id+'-motion.json')).write_text(json.dumps(data))


