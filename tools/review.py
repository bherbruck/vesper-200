"""Run after motion.py. Rebuild the assembly schedules and check report."""
import csv, math, collections,json,tempfile,pathlib
P=pathlib.Path
cache=P(tempfile.gettempdir())/'Vesper200-review'
d=json.loads((cache/'model.json').read_bytes())
s=d['stats'];t=d['tree'];m=d['meta'];root=P(d['paths']['V200']).parent
out=root/'70 Review';out.mkdir(exist_ok=True)
def write(name,rows):
 with open(out/name,'w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
q=collections.Counter()
def walk(k):
 q[k]+=1
 for child in t[k]:walk(child)
walk('V200')
leaves=sorted(k for k in q if not t[k]); assert sum(q[k]for k in leaves)==2796
write('Flight BOM.csv',[['ID','Name','Qty','Unit kg','Extended kg','Material and fabrication assumptions','Native file']]+[[k,m[k][0],q[k],round(s[k]['kg'],6),round(s[k]['kg']*q[k],5),m[k][1],m[k][2]]for k in leaves])
write('Assembly tree.csv',[['Parent','Component','Name','Per parent','Flight quantity','Native file']]+[[k,j,m[j][0],n,q[j],m[j][2]]for k in sorted(t)for j,n in collections.Counter(t[k]).items()])
def size(k):return [round(b-a,4) for a,b in zip(*s[k]['bbox'])]
assert size('V200')==[79740,57950,5440] and size('L00')==[4030,5960,2630]
assert size('S10')[:2]==[4800,5400] and size('S11')[2]==.12 and size('T12')==[.4,2560,2600]
assert size('S22')[0]==200
def holes(k,diam):
 return [h for h in s[k]['checks']['inspect.holes']['holes'] if abs(h['diameter']-diam)<1e-5]
assert len(holes('S21',130.5))==1 and len(holes('T14',10.3))==1
for k in ['C11','C12']:
 assert sorted([tuple(round(v,3) for v in h['center'][:2])for h in holes(k,6.6)])==[(a,b)for a in (-385,385)for b in (-185,185)]
 assert abs(s[k]['checks']['inspect.thickness']['thinnest']['thickness']-1.5)<1e-5
assert len(holes('C40',18))==10 and len(holes('C12',18))==2
assert len(holes('S21',9))==len(holes('S22',9))==4
vr=[['ID','X mm','Y mm','Z mm','Bodies','kg','Rebuild variants passed','Candidate pairs','Overlaps','Unchecked','Rigid','Revolute','Sampled min wall mm']]
for k in sorted(t):
 a=s[k]['checks'];i=a.get('inspect.interference',{});j=a.get('joint.list',{});ps=a.get('inspect.parameter_sweep',{}).get('summary',{})
 if i:assert not any(i[z] for z in ['count','unchecked','budget_exceeded','truncated','pairs_not_checked','pairs_excluded'])
 if j:assert not j['conflicts'] and not j['floating'] and not j['errors']
 if ps:assert ps['ok']==2 and ps['failed']==0
 typ=j.get('summary',{}).get('by_type',{})
 vr.append([k,*size(k),s[k]['count'],round(s[k]['kg'],5),ps.get('ok',''),i.get('pairs_candidate',''),i.get('count',''),len(i['unchecked']) if i else '',typ.get('rigid',''),typ.get('revolute',''),a.get('inspect.thickness',{}).get('thinnest',{}).get('thickness','')])
write('Geometry checks.csv',vr)
mr=[['Test','Joint','Degrees','Moved','Min X','Min Y','Min Z','Max X','Max Y','Max Z','Pose overlaps','Unchecked']]
for k in ['V200','T90']:
 data=json.loads((cache/(k+'-motion.json')).read_bytes());batch=[]
 for c,r in data:
  if c['command']=='joint.drive':
   assert r['moved'] and not r['errors'] and not r['conflicts'] and abs(r['values'][0]['value']-c['params']['value'])<1e-6
   line=[k,c['params']['joint'],c['params']['value'],True]
  elif c['command']=='occurrence.properties':
   line.extend(round(x,4) for x in r['bbox']['min']+r['bbox']['max']);batch.append(line)
  else:
   assert not r['count'] and not r['unchecked'] and not r['truncated'] and not r['budget_exceeded']
   for row in batch:mr.append(row+[0,0])
   batch=[]
write('Motion samples.csv',mr)
A=q['S12']*1.188*1.325;R=q['T12']*2*2.56*2.6
def power(eff=.30,aging=.89):return A*1.361*eff*.94*.91*aging*.97*.996
def thermal(T,env=105):return R*(5.670374419e-8*T**4*.9*.84-env)/1000
extra={'Deployment drives, drums, end fittings and locks':150,'Harness, connectors and optical jumpers':110,'Manifold caps, hoses, isolation valves and wicks':95,'All working fluids and charge':165,'Navigation, sensors, radios, desaturation and antennas':60,'Fasteners, local reinforcements and coatings':70,'Vehicle separation and capture fittings':70,'Propellant and storage allowance':100}
mass=s['V200']['kg'];wet=mass+sum(extra.values())
write('Mass ledger.csv',[['Line','kg','Basis']]+[[m[k][0],round(s[k]['kg']*q[k],3),'Model plus effective densities']for k in ('B01','S00','T00')]+[[k,v,'Allowance only']for k,v in extra.items()]+[['Estimated wet',round(wet,3),'Before reserve'],['Unallocated',round(3000-wet,3),'Ceiling less estimate']])
write('Sensitivity.csv',[['Fin K','Absorbed flux W per m2','Rejected kW','Margin vs 218 kW divided by 0.97']]+[[T,e,round(thermal(T,e),2),round(thermal(T,e)-218/.97,2)]for e in [85,105,130]for T in range(315,351,5)]+[[],['Cell efficiency','Retained power','Available kW','Margin vs 218 kW']]+[[f,g,round(power(f,g),2),round(power(f,g)-218,2)] for f in [.26,.28,.3] for g in [.8,.85,.89,.93]])
print(len(leaves),len(q),len(t),len(vr),mass,wet,A,R,power(),thermal(335),thermal(330),power(.26,.8))
print(sum(len(t[k])-1 for k in q if t[k])-4)

