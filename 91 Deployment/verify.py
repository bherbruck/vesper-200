"""Exercise both trim signs and perturb the six new part histories without writing CAD."""
import math
from revise import out,C,run,csv
for code,key,n in [('B31','wall',2),('T22','depthCut',4),('S31','wall',.65),('S32','skin',2),('S33','bore',15.25),('S34','skin',.12)]:
 C('inspect.parameter_sweep',parameter=key,values=[n,n*1.01])
 r=run(src=next(out.glob(code+' *.scprt')))[0]
 print(code,r['summary'],flush=True)
 assert r['summary']['ok']==2
for code,joint in [('V204','Trim '),('V203','Index ')]:
 src=next(out.glob(code+' *.scasm'))
 if code=='V203':C('motion.play',study='Stowed to operating geometry',step=330,quiet=True)
 for a in [5,-5,0]:
  for wing in ['RF','RA','LF','LA']:C('joint.drive',joint=joint+wing,value=a,quiet=True)
  C('inspect.interference')
  C('inspect.measure')
 results=run(src=src)
 for i,r in enumerate(results):
  if 'interferences' in r:
   print(code,r['checked'],r['count'],str(r['interferences'])[:450],flush=True)
   assert not any(r[k] for k in ['count','truncated','budget_exceeded','unchecked'])
   bs=results[i+1]['bodies']
   ang=math.radians([5,-5,0][i//6])
   def dz(b):return b['bbox']['max'][2]-b['bbox']['min'][2]
   def check(prefix,n,w,h):
    q=[b for b in bs if b['name'].startswith(prefix)]
    assert len(q)==n,(prefix,len(q))
    error=max(abs(dz(b)-(w*abs(math.sin(ang))+h*math.cos(ang))) for b in q)
    print(prefix,len(q),'maximum deviation mm',round(error,5),flush=True)
    assert error<.05
   check('S23',4,5400,240)
   if code=='V204':
    check('S11',32,5400,.12)
    check('S14',64,60,70)
   else:
    for q in ['RF','RA','LF','LA']:
     check('Web '+q+' boom',2,60,70)
   for prefix in ('S23','S31','S11','Web'):
    q=[(b['name'],round(b['center_of_mass'][2],2)) for b in bs if b['name'].startswith(prefix)]
    if q:print(prefix,len(q),min(x[1] for x in q),max(x[1] for x in q))
