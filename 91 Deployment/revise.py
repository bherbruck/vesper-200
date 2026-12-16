"""Generate a new, independent native study from Vesper's existing linked CAD files."""
from pathlib import Path
import subprocess as sp, json, sys, math,csv
P=Path
root=P(__file__).resolve().parents[1]
out=root/'91 Deployment'
out.mkdir(exist_ok=True)
target=out/'V203 Axial deployment.scasm'
cs=[];seen={}
def C(c,**p):cs.append(dict(command=c,params=p))
def run(src=None,dst=None):
 args=['solidcraft-cli','run','-','--param-check','strict','--results']
 if dst:args+=['--save',str(dst)]
 if src:args+=['--in',str(src)]
 r=sp.run(args,input=json.dumps({'commands':cs}).encode(),capture_output=True)
 if r.returncode:print(r.stderr.decode()[-850:],r.stdout.decode()[-600:]);sys.exit(1)
 res=json.loads(r.stdout)
 for cmd,v in zip(cs,res):
  if v.get('errors') or v.get('conflicts') or v.get('floating') or v.get('warning') or v.get('unmoved'):print(cmd['command'],str(v)[:550])
 cs.clear()
 return res
def add(code,x=0,y=0,angle=0,axis=[0,0,1],parent=None,key=None,point=None,limit=None,z=0,axisJ=[0,0,1]):
 p=next(p for p in root.rglob(code+' *.sc*') if p.suffix in ('.scasm','.scprt'))
 seen[code]=seen.get(code,0)+1
 nm='Bank pivot' if code=='T15' and not seen.get('T22') else p.stem
 ref=nm+':'+str(seen[code])
 C('component.insert_design',path=str(p),name=nm,reuse=True,structure=p.suffix=='.scasm',translate=[x,y,z],angle=str(angle)+' deg',axis=axis)
 if parent:
  if key:C('joint.as_built',a=parent,b=ref,type='revolute',at=dict(occurrence=parent,point=point,z=axisJ),limits=[limit],name=key,quiet=True)
  else:C('joint.as_built',a=parent,b=ref,type='rigid',name='Fix '+ref,quiet=True)
 return ref

name='Stowed to operating geometry'
keys=[];tips=[]
def finish(path):
 C('inspect.interference')
 C('inspect.measure')
 r=run(dst=path)
 assert not r[-2]['count'] and not r[-2]['unchecked'] and all(b['closed']for b in r[-1]['bodies'])
 print(path.name,r[-1]['body_count'],r[-1]['total']['mass_g'],flush=True)
 seen.clear()
def hardware():
 tag='T22 Root transition with relief'
 C('parameters.add',name='depthCut',expression='4 mm')
 C('solid.box',length=50,width=80,height=240,center=[0,40,0],name='Transition',body_name=tag,operation='new')
 for z in [-63,0,63]:
  C('solid.box',length='depthCut+1 mm',width=48,height=28,center=['-26 mm+(depthCut+1 mm)/2',58,z],name='Ear relief '+str(z),operation='cut',targets=[tag])
 C('material.create',name='Thermal transition effective',density_g_cm3=1.2)
 C('material.assign',bodies=[tag],material='Thermal transition effective')
 C('appearance.assign',bodies=[tag],color='#B6C6D4')
 finish(out/(tag+'.scprt'))
 base=add('T22')
 for z in [-92,-34,34,92]:
  add('T14',0,-1240,180,[0,1,0],parent=base)
  cs[-2]['params']['translate'][2]=z
 add('T15',-40,60,parent=base)
 finish(out/'T31 Relieved knuckle.scasm')
 tag='B31 Radiator pedestal'
 C('parameters.add',name='wall',expression='2 mm')
 C('solid.box',length=50,width=240,height=430,center=[0,0,215],name='Pedestal',body_name=tag,operation='new')
 C('solid.box',length='50 mm-2*wall',width='240 mm-2*wall',height=432,center=[0,0,215],name='Core',operation='cut',targets=[tag])
 C('material.create',name='Carbon epoxy laminate effective',density_g_cm3=1.56)
 C('material.assign',bodies=[tag],material='Carbon epoxy laminate effective')
 C('appearance.assign',bodies=[tag],color='#536C89')
 finish(out/(tag+'.scprt'))
 base=add('B00')
 for s in [-1,1]:
  add('C01',450*s,parent=base);add('C53',450*s,parent=base)
  for x in [92,808]:
   add('C40',x*s,parent=base);cs[-2]['params']['translate'][2]=43
  for j in [-1,1]:add('E00',450*s,2220*j,0 if j==1 else 180,parent=base)
  add('B31',s*970,0,0 if s==1 else 180,[0,1,0],parent=base,z=s*130)
  add('T31',s*970,0,90 if s==1 else 180,[1,0,0] if s==1 else [0,-1,1],parent=base,z=s*560)
 add('E20',parent=base)
 finish(out/'B03 Deployment bus.scasm')
if __name__=='__main__':
 if '--hardware' in sys.argv:hardware()
 base=add('B03')
 C('parameters.add',name='payOut',expression='300 mm')
 C('parameters.add',name='rollRad',expression='sqrt((180 mm)^2 + ((260 mm)^2 - (180 mm)^2) * (38440 mm - payOut) / (38140 mm))')
 def ease(u):return (1+math.cos(math.pi*u))/2
 for side in [1,-1]:
  for y in [2720,-2720]:
   code=('R' if side>0 else 'L')+('F' if y>0 else 'A')
   joint='Index '+code
   drive=add('S20',side*1000,y,0 if side>0 else 180,parent=base,key=joint,point=[side*1100,y,0],axisJ=[1,0,0],limit=[-5,5])
   keys.append(dict(joint=joint,points=[[0,0],[330,0]]))
   nm='Web '+code
   C('component.create',name=nm,parent='root',activate=True)
   C('solid.box',name=nm+' laminate',length='payOut',width=5400,height=.32,center=[f'{side}*(1390 mm + payOut/2)',y,.16],operation='new',body_name=nm)
   C('appearance.assign',bodies=[nm],color='#213D80')
   C('solid.cylinder',name=nm+' wound envelope',radius='rollRad',height=5400,base=[f'{side}*(1390 mm + payOut)',y-2700,'-rollRad'],axis='Y',operation='new',body_name=nm+' roll')
   C('appearance.assign',bodies=[nm+' roll'],color='#2460AD')
   for s in [-1,1]:
    title=nm+' boom '+str(s)
    C('solid.box',name=title,length='payOut-rollRad',width=60,height=70,center=[f'{side}*(1390 mm+(payOut-rollRad)/2)',y+s*2670,-35],operation='new',body_name=title)
    C('appearance.assign',bodies=[title],color='#C29237')
   C('component.activate',component='root')
   C('joint.as_built',a=drive,b=nm+':1',type='rigid',name='Clamp '+code,quiet=True)
  parent=base
  for i in range(10):
   ax=([0,1,1] if i%2 else [1,0,0]) if side>0 else ([1,0,0] if i%2 else [0,-1,1])
   ang=(180 if i%2 else 90) if side>0 else (-90 if i%2 else 180)
   joint=('Upper' if side>0 else 'Lower')+' hinge '+str(i)
   start=(-1)**i*(90 if i==0 else 180)
   args=dict(key=joint,point=[side*(970-40*(-1)**i),0,side*(620+i*2600)],axisJ=[0,-1,0],limit=sorted([0,start]))
   keys.append(dict(joint=joint,points=[[k,round(start*ease(k/150),7)] for k in range(0,151,3)]+[[330,0]]))
   parent=add('T20',side*970,0,ang,ax,parent=parent,z=side*(1920+i*2600),**args)
   if i<9:add('T15',side*(970+40*(-1)**i),0,90,[1,0,0],parent=parent,z=side*(3220+i*2600))
  tips.append(parent)
 params=[dict(step=k,name='payOut',value=str(round(300+38140*(1-ease(max(0,k-150)/180)),5))+' mm') for k in [0,*range(150,331)]]
 C('motion.study',name=name,steps=330,keys=keys,params=params)
 C('motion.play',study=name,step=0,quiet=True)
 C('joint.list',summary=True,quiet=True,moving_only=True)
 C('inspect.interference')
 r=run(dst=target)
 print('definition',str(r[-4])[:250],r[-2]['summary'],r[-1]['checked'],r[-1]['count'],str(r[-1]['interferences'])[:480],flush=True)
 assert not r[-2].get('floating') and r[-2]['summary']['by_type']['revolute']==24 and not r[-1]['count']
 rows=[['Step','X extent mm','Y extent mm','Z extent mm','Max radius from Y mm','Overlaps','Unchecked','Bodies']]
 for k in [0,330,75,150,240,15,30,45,60,90,105,120,135,165,180,195,210,225,255,270,285,300,315,3,147]:
  C('motion.play',study=name,step=k,quiet=True)
  C('inspect.interference')
  C('inspect.measure')
  a,d,m=run(src=target)
  bs=m['bodies']
  dims=[round(max(b['bbox']['max'][i] for b in bs)-min(b['bbox']['min'][i] for b in bs),3)for i in range(3)]
  rad=max(math.hypot(max(abs(b['bbox'][s][0])for s in ['min','max']),max(abs(b['bbox'][s][2])for s in ['min','max'])) for b in bs)
  print('sample',k,dims,rad,d['checked'],d['count'],str(d['interferences'])[:480],flush=True)
  assert not any(d[l] for l in ['truncated','unchecked','budget_exceeded','count']) and not a.get('conflicts') and not a.get('unmoved')
  rows.append([k,*dims,round(rad,3),d['count'],len(d['unchecked']),d['checked']])
  with (out/'Deployment checks.csv').open('w',newline='') as file:csv.writer(file).writerows([rows[0],*sorted(rows[1:])])
 assert rows[2][1]==80020 and rows[2][2]==10840
