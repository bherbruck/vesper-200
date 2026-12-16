"""Generate the linked, fully detailed operating variant after revise.py."""
from revise import add,C,finish,run,out,seen,csv
def part(tag,dim,nom,features,mat,rho,color):
 C('parameters.add',name=dim,expression=nom)
 for i,f in enumerate(features):
  k=dict(operation='new',body_name=tag) if not i else dict(operation=f[0],targets=[tag])
  if len(f)==3:
   a,b,c=f[1]
   C('solid.box',length=a,width=b,height=c,center=f[2],name=tag+' '+str(i),**k)
  else:C('solid.cylinder',radius=f[1],height=f[2],axis='Y',base=f[3],name=tag+' '+str(i),**k)
 C('material.create',name=mat,density_g_cm3=rho)
 C('material.assign',bodies=[tag],material=mat)
 C('appearance.assign',bodies=[tag],color=color)
 finish(out/(tag+'.scprt'))
cf=('Carbon epoxy laminate effective',1.56,'#475E78')
al=('Aluminum alloy',2.7,'#C8D5E0')
part('S31 Winding tube','wall','0.65 mm',[('',180,5268,[0,-2634,0]),('cut','180 mm-wall',5270,[0,-2635,0])],*cf)
part('S32 End disc','skin','2 mm',[('',180,'skin',[0,0,0]),('join',15,55,[0,'skin',0]),('cut',10,60,[0,-1,0])],*al)
part('S33 Tip cheek','bore','15.25 mm',[('',[200,18,145],[-70,0,37.5]),('cut','bore',20,[0,-10,0]),('cut',[91,20,86],[-108,0,37.5])],*al)
part('S34 Web leader','skin','0.12 mm',[('',[40,5268,'skin'],[-20,0,'skin/2'])], 'Polyimide laminate',1.42,'#294A8C')
wing=add('S20')
for j in range(8):add('S10',2790+4800*j,parent=wing)
add('S31',38830,z=-180,parent=wing)
add('S34',38830,parent=wing)
for b in [-1,1]:
 add('S32',38830,2634*b,0 if b>0 else 180,[1,0,0],z=-180,parent=wing)
 add('S33',38830,2670*b,z=-180,parent=wing)
finish(out/'S01 Wing with drum.scasm')
base=add('B03')
for a in [1,-1]:
 for b in [1,-1]:
  code=('R' if a>0 else 'L')+('F' if b>0 else 'A')
  add('S01',1000*a,2720*b,0 if a>0 else 180,parent=base,key='Trim '+code,point=[1100*a,2720*b,0],axisJ=[1,0,0],limit=[-5,5])
 add('T00',970*a,0,90 if a==1 else 180,[1,0,0] if a==1 else [0,-1,1],parent=base,z=620*a)
C('inspect.interference')
C('inspect.measure')
C('joint.list',summary=True,quiet=True)
*_,d,m,j=run(dst=out/'V204 Axial operating assembly.scasm')
print(j['summary'],d['checked'],d['count'],str(d['interferences'])[:500])
assert not any(d[l] for l in ['truncated','unchecked','budget_exceeded','count']) and not j.get('floating') and not j.get('conflicts')
bs=m['bodies']
print(m['total']['mass_g'], [round(max(b['bbox']['max'][i] for b in bs)-min(b['bbox']['min'][i] for b in bs),3)for i in range(3)])
print(list(bs[0]))
with (out/'Mass estimate.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['Item','kg'])
 mass=m['total']['mass_g']/1000
 for key,v in [('Operating geometry',mass),('Allowances from V200 pending reassessment',820),('Estimated wet',mass+820),('Remaining to 3000 kg',2180-mass)]:w.writerow([key,round(v,3)])
