"""Generate a new, independent native study from Vesper's existing linked CAD files."""
from pathlib import Path
import subprocess as sp, json, sys, math,csv
P=Path
root=P(__file__).resolve().parents[1] if P(__file__).parent.name=='90 Animation' else P.home()/'Desktop'/'satellite'
out=root/'90 Animation'
out.mkdir(exist_ok=True)
target=out/'V201 Radiator deployment.scasm'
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
def add(code,x=0,y=0,angle=0,axis=[0,0,1],parent=None,key=None,point=None,limit=None):
 p=next((root/{'B':'10 Structure','S':'30 Solar','T':'40 Thermal'}[code[0]]).rglob(code+' *.sc*'))
 seen[code]=seen.get(code,0)+1
 nm='Bank pivot' if code=='T15' else p.stem
 ref=nm+':'+str(seen[code])
 C('component.insert_design',path=str(p),name=nm,reuse=True,structure=p.suffix=='.scasm',translate=[x,y,0],angle=str(angle)+' deg',axis=axis)
 if parent:
  if key:C('joint.as_built',a=parent,b=ref,type='revolute',at=dict(occurrence=parent,point=point,z=[0,0,1]),limits=[limit],name=key,quiet=True)
  else:C('joint.as_built',a=parent,b=ref,type='rigid',name='Fix '+ref,quiet=True)
 return ref
name='Open both radiator banks'
keys=[];tips=[]
base=add('B01')
for side in [1,-1]:
 for y in [2720,-2720]:add('S00',side*1000,y,0 if side>0 else 180,parent=base)
 parent=base
 for i in range(10):
  # Rz(180) Ry(180) = Rx(180) on the aft bank.
  ax=[0,1,0] if side>0 else ([1,0,0] if i%2 else [0,0,1])
  ang=180 if side<0 or i%2 else 0
  args={}
  if i:
   joint=('Forward' if side>0 else 'Aft')+' hinge '+str(i)
   start=(-1)**i*(90 if i==1 else 180)
   args=dict(key=joint,point=[-40*side*(-1)**i,side*(2960+i*2600),0],limit=sorted([0,start]))
   keys.append(dict(joint=joint,points=[[k,round(start*(1+math.cos(k*math.pi/180))/2,7)] for k in range(0,181,3)]))
  parent=add('T20',0,side*(4260+i*2600),ang,ax,parent=parent,**args)
  if i<9:add('T15',40*side*(-1)**i,side*(5560+i*2600),parent=parent)
 tips.append(parent)
C('motion.study',name=name,steps=180,keys=keys)
C('joint.list',summary=True,quiet=True,moving_only=True)
C('inspect.interference')
r=run(dst=target)
print('definition',str(r[-3])[:210],r[-2]['summary'],r[-1]['checked'],r[-1]['count'],flush=True)
assert not r[-2].get('floating') and r[-2]['summary']['by_type']['revolute']==18 and not r[-1]['count']
rows=[['step','lead angle deg','aft tip Y mm','forward tip Y mm','overlap count','unchecked','solids']]
for k in [0,30,60,90,120,150,180]:
 C('motion.play',study=name,step=k,quiet=True)
 for tip in tips:C('occurrence.properties',occurrence=tip)
 C('inspect.interference')
 a,b,c,d=run(src=target)
 y0=b['total']['bbox']['max'][1];y1=c['total']['bbox']['min'][1]
 print('sample',k,round(y0,3),round(y1,3),d['checked'],d['count'],str(d['interferences'])[:220],flush=True)
 assert not any(d[l] for l in ['truncated','unchecked','budget_exceeded','count']) and d['checked']==2796 and abs(y0+y1)<.01
 rows.append([k,round(-45*(1+math.cos(k*math.pi/180)),4),round(y1,4),round(y0,4),d['count'],len(d['unchecked']),d['checked']])
assert rows[1][3]<6400 and rows[-1][3]==28975
with (out/'Radiator motion checks.csv').open('w',newline='') as f:csv.writer(f).writerows(rows)


