"""Vesper 200 | native SolidCraft construction and inspection. Run inside the repository."""
import json, math, sys, pathlib, subprocess as sp,os,collections,time,hashlib
P=pathlib.Path
root=P(__file__).resolve().parent.parent
tmp=P(os.environ.get('TEMP','.'))/'Vesper200-review'
tmp.mkdir(exist_ok=True)
paths={}; meta={};tree={};stats={}
def cmd(c,**k):return dict(command=c,params=k)
def run(cs,path=None,source=None):
 args=['solidcraft-cli','run','-','--results','--param-check','strict']
 if path:args+=['--save',str(path)]
 if source:args+=['--in',str(source)]
 r=sp.run(args,input=json.dumps({'commands':cs}).encode(),capture_output=True)
 if r.returncode:
  print(r.stderr.decode()[-1400:],r.stdout.decode()[-600:]);raise ValueError(path)
 return json.loads(r.stdout)
def build(id,folder,title,cs,children=[],notes='',sweep=None,inspect=False):
 path=root/folder/(id+' '+title+('.scasm' if children else '.scprt'));path.parent.mkdir(exist_ok=True,parents=True)
 paths[id]=path;tree[id]=children;meta[id]=[title,notes,str(path.relative_to(root))]
 a=tmp/(id+'.json');key=hashlib.sha256((str(path)+str(cs)+str([stats[c]['key'] for c in children])).encode()).hexdigest()
 if path.exists() and a.exists() and (d:=json.loads(a.read_bytes()))['key']==key and path.stat().st_mtime_ns==d.get('stamp'):
  stats[id]=d; return
 print(id,title,flush=True,end=' ')
 if inspect:cs.extend([cmd('inspect.holes'),cmd('inspect.thickness',min=0.99)])
 if sweep:cs.append(cmd('inspect.parameter_sweep',parameter=sweep[0],values=[sweep[1],sweep[1]*1.01]))
 if children:cs.extend([cmd('joint.list',summary=True,dof_free_only=True,moving_only=True),cmd('inspect.interference')])
 cs.append(cmd('inspect.measure'))
 rs=run(cs,path)
 for c,r in zip(cs,rs):
  if r.get('errors') or r.get('conflicts') or r.get('warning') or r.get('warnings'):print(c,str(r)[:380])
  if c['params'].get('operation') in ['cut','join']:assert r['changed_bodies'] and not r['created_bodies'],(c,r)
  if c['command']=='inspect.parameter_sweep':
   assert not any(x in str(r) for x in ["'ok': False","'ok': false"]),(id,r)
  if c['command']=='inspect.interference':
   if r['count'] or r['unchecked'] or r['truncated'] or r['budget_exceeded']:print('CHECK',str(r)[:1200]);raise ValueError(id)
  if c['command']=='joint.list':
   assert not r['errors'] and not r['conflicts'] and not r['floating'],str(r)[:600]
 m=rs[-1];bs=m['bodies']
 assert all(b['closed'] and b.get('mass_g',0)>0 for b in bs),str([b['name'] for b in bs if not b.get('mass_g')][:6])
 assert len(bs)==(sum(stats[x]['count'] for x in children) if children else 1),len(bs)
 bbox=[[round(f(b['bbox'][k][j] for b in bs),5) for j in range(3)]for f,k in [(min,'min'),(max,'max')]]
 mass=m['total']['mass_g']/1e3
 if children:assert abs(mass-sum(stats[x]['kg'] for x in children))<0.001,(id,mass,sum(stats[x]['kg'] for x in children))
 d=dict(key=key,stamp=path.stat().st_mtime_ns,kg=mass,count=len(bs),bbox=bbox,checks={c['command']:r for c,r in zip(cs[:-1],rs) if c['command'].startswith(('inspect.','joint.list'))})
 stats[id]=d;a.write_text(json.dumps(d));print(len(bs),round(mass,3),flush=True)
silver='#B6C6D4';coal='#263447';gold='#DD9131';ice='#DFEAED';navy='#233A80';copper='#D46935';blue='#367CBB';teal='#168C94';dark='#111B2D'
al=('Al 6061 stock',2.70); cf=('CFRP laminate',1.56);ti=('Ti64 stock',4.43);ss=('A286 stock',7.94)
def part(id,title,mat,color,note,**params):
 global cs,tag,sweep,info
 tag=id+' '+title;info=(id,title,mat,color,note)
 cs=[cmd('parameters.add',name=k,expression=v) for k,v in params.items()];sweep=next(iter(params.items()),None)
def geo(c,n,op,**kw):
 cs.append(cmd('solid.'+c,name=n,operation=op,**kw,**({'body_name':tag} if op=='new' else {'targets':[tag]})))
def box(s,p,n='Blank',op='new'):geo('box',n,op,length=s[0],width=s[1],height=s[2],center=p)
def cut(s,p,n='Through profile'):box(s,p,n,'cut')
def cyl(r,h,p=(0,0,0),ax='Z',n='Turn blank',op='new'):geo('cylinder',n,op,radius=r,height=h,base=p,axis=ax)
def bore(r,h,p,ax='Z',n='Bore'):cyl(r,h,p,ax,n,'cut')
def fillet(pts,r,n='Corner radii'):cs.append(cmd('solid.fillet',radius=r,edges=pts,name=n))
def finish(check=False):
 id,t,(mt,rho),col,note=info
 cs.extend([cmd('material.create',name=mt,density_g_cm3=rho),cmd('material.assign',material=mt,bodies=[tag]),cmd('appearance.assign',bodies=[tag],color=col,pbr=dict(metallic=0.55 if col in [silver,gold,copper] else .16,roughness=.34,dielectric_ior=1.5))])
 build(id,folder+'/Parts',t,cs,notes=mt+' / '+note,sweep=sweep,inspect=check)
def sheet(id,title,mat,col,note,L,W,T):
 part(id,title,mat,col,note,gauge=T,span=L,chord=W);box(['span','chord','gauge'],[0,0,'gauge/2'],'Cut to size');finish()
def begin():
 global ass,occ,base,children
 ass=[];occ=collections.Counter();base=None;children=[]
def put(c,x=0,y=0,z=0,ang=0,ax=[0,0,1],at=None,j=None,parent=None):
 global base
 nm=c+' '+meta[c][0];occ[c]+=1;children.append(c);ref=nm+':'+str(occ[c])
 ass.append(cmd('component.insert_design',name=nm,path=str(paths[c]),translate=[x,y,z],angle=str(ang)+' deg',axis=ax,reuse=True,structure=bool(tree[c])))
 if base:
  anchor=parent or base;key=dict(a=anchor,b=ref,quiet=True,name=('Seat '+ref),type='rigid')
  if j:key.update(name=j[0],type='revolute',limits=[j[2]])
  if at:key['at']=dict(occurrence=anchor,point=at,z=j[1] if j else [0,0,1])
  ass.append(cmd('joint.as_built',**key))
 else:base=ref
 return ref
def asm(id,title,nt=''):build(id,folder,title,ass,children,nt)
pm=(-1,1)
folder='30 Solar'
sheet('S11','Blanket carrier',('Polyimide composite',1.42),coal,'Laminated web section with reinforced edges. Continuous across bays.',4800,5400,.12)
sheet('S12','IMM string mat',('Encapsulated IMM effective',1.95),navy,'Purchased flexible module target 390 g per square metre. Cell pattern inside module omitted.',1188,1325,.2)
sheet('S13','Collector foil',('Copper foil',8.96),gold,'Slit insulated Cu ribbon. Insulation omitted.',4800,8,.08)
part('S14','Deployable edge boom',cf,silver,'Co-cured collapsible tubular boom. Section shown deployed, web length between splices.',wall=.5,runL=4800)
box(['runL',60,70],[0,0,-35],'Deployed section');cut(['runL+2','60-2*wall','70-2*wall'],[0,0,-35]);finish()
begin();put('S11')
for i in range(4):
 for k in range(4):put('S12',(i-1.5)*1200,(k-1.5)*1340,.12)
for y in [-2690,-1340,0,1340,2690]:put('S13',0,y,.12)
for s in pm:put('S14',0,2670*s)
asm('S10','Rollout bay','Repeat web segment. Bond string mats and edge booms to carrier.')

def boltPattern(x,depth,offset,rad=4.5):
 for i in pm:
  for k in pm:bore(rad,depth,[x,i*offset,k*offset],'X','Mount '+str(i)+' '+str(k))
part('S21','Drive housing',al,silver,'Turn and face. Four M8 clearance holes to side rail. Motor internals by supplier.',fitDia=130.5)
cyl(124,10,[0,0,0],'X');cyl(76,150,[10,0,0],'X','Bearing barrel','join');bore('fitDia/2',162,[-1,0,0],'X','Journal bore');boltPattern(-1,12,72);finish(True)
part('S22','Hollow roll spindle',al,gold,'Turn from billet. Grind and coat bearing lands. Flange PCD 175.36.',boreDia=118)
cyl(65,190,[10,0,0],'X');cyl(108,10,[200,0,0],'X','Flange','join');bore('boreDia/2',202,[9,0,0],'X');boltPattern(199,12,62);finish(True)
part('S23','Root spar',cf,coal,'Two bladder moulded shells. Local metal inserts inboard, M8 pattern.',wall=2.5)
box([180,5400,240],[300,0,0]);cut(['180-2*wall',5402,'240-2*wall'],[300,0,0]);boltPattern(209,6,62);finish()
part('S24','Tip batten',cf,gold,'Pultrusion with protective wrap. Bond to boom end plugs.',wall=1)
box([80,5400,70],[0,0,-35]);cut(['80-2*wall',5402,'70-2*wall'],[0,0,-35]);finish()
part('S25','M8 shoulder fastener',ss,silver,'Procure socket head, nominal shank. Thread and drive detail simplified.',grip=22)
cyl(6.5,8,[192,0,0],'X');cyl(4,'grip',[200,0,0],'X','Grip','join');bore(3.1,5,[191,0,0],'X','Drive envelope');finish()
part('S26','Flanged nutplate',ti,silver,'Bond inside spar before closeout. Thread modelled at clearance.',bossR=12)
cyl('bossR',11,[212.5,0,0],'X');bore(4.1,13,[212,0,0],'X');finish()
begin();put('S22');put('S23',at=[210,0,0])
for i in pm:
 for k in pm:
  put('S25',0,62*i,62*k);put('S26',0,62*i,62*k)
asm('S20','Rotating yoke')
begin();put('S20')
for i in range(8):put('S10',2790+4800*i)
put('S24',38830)
asm('S00','Solar wing')
folder='40 Thermal'
part('T11','Condenser rail',al,silver,'Multiport extrusion, cap at panel joints. Flex connections and internal porting pending.',wall=1.1)
box([50,2560,120],[0,0,60])
for q in range(3):cut(['50-2*wall',2562,'40-2*wall'],[0,0,20+q*40],'Flow cell '+str(q+1))
finish()
part('T12','Graphite fin',('Encapsulated graphite',1.84),ice,'Encapsulate pyrolytic graphite plies. White low absorptance coat both sides. No hinge loads through plies.',gauge=.4)
box(['gauge',2560,2600],['gauge/2',0,1420],'Laminate');finish()
part('T13','Flat heat pipe',al,silver,'Extrude multiport flat pipe, wick and charge separately. Seal weld ends. Wick and closures omitted.',wall=.45)
box([6,24,2680],[-3,0,1380])
for k in [-8,0,8]:cut(['6-2*wall','8-2*wall',2682],[-3,k,1380],'Vapour passage '+str(k))
finish()
# continuous flange contact between flat pipes and condenser from z=40 to 120
# Place pipes against the header side wall, with 80 mm lap.
part('T14','Hinge ear',al,gold,'Machine paired hinge leaves. Bond foot to reinforced header wall.',pinFit=10.3)
box([30,75,24],[40,1277.5,0]);fillet([[i,1315,0] for i in (25,55)],10)
bore('pinFit/2',26,[40,1300,-13]);finish(True)
part('T15','Hinge pin',ti,silver,'Ground pin. Retainer omitted.',pinDia=10)
cyl('pinDia/2',222,[0,0,-111]);cyl(8,4,[0,0,111],'Z','Head','join');finish()
begin();put('T11');put('T12',-25)
for i in range(16):put('T13',-25,(i-7.5)*160)
asm('T10','Radiator half leaf','Heat pipes lap 80 mm over header. Bond to fin and braze saddles before charging.')
begin();put('T10');put('T10',0,0,0,180,[0,1,0])
# lugs on x=25 side at +Y, -25 side at -Y. avoid overlapping heat pipes by limiting y extent
for v in [-92,-34,34,92]:put('T14',0,0,v)
for v in [-63,0,63]:put('T14',0,0,v,180)
asm('T20','Folding radiator leaf')
begin()
for i in range(10):
 h=(-1)**i
 leaf=put('T20',0,1300+i*2600,0,180*(i%2),[0,1,0],at=[-40*h,i*2600,0])
 if i<9:put('T15',40*h,2600*(i+1),0,parent=leaf)
asm('T00','Radiator bank','Rigid at deployed stops in vehicle. Pin centres alternate sides for concertina stack.')
folder='20 Compute'
corners=[(i*385,k*185) for i in pm for k in pm]
def padholes():
 for x,y in corners:bore(3.3,14,[x,y,-1],'Z','Clearance '+str(x)+' '+str(y))
part('C11','Channel plate',al,silver,'Mill from braze-compatible stock. R6 corners. Fifteen flow dividers. Braze to cover before final machining.',floorT=1.5)
box([800,400,'6+floorT'],[0,0,'(6+floorT)/2'])
fillet([[i*400,k*200,4] for i in pm for k in pm],14)
cut([760,350,7],[0,0,'floorT+3.5'],'Machine plenums')
fillet([[i*380,k*175,4] for i in pm for k in pm],6,'End mill radius')
for i in range(-7,8):box([670,3,6],[0,21.875*i,'floorT+3'],'Flow web '+str(i+8),'join')
fillet([[i*335,k*21.875+j*1.5,5] for i in pm for k in range(-7,8) for j in pm],1.45,'Round rib ends')
padholes();finish(True)
part('C12','Braze cover',al,silver,'Vacuum braze to channel plate. Lap device lands. Ports under welded unions.',skinT=1.5)
box([800,400,'skinT'],[0,0,'skinT/2']);fillet([[i*400,k*200,.75] for i in pm for k in pm],14);padholes()
for i in pm:bore(9,4,[i*358,0,-1],'Z','Coolant port '+str(i))
finish(True)
part('C13','Fluid union',al,blue,'Turn, weld to cover. Face seal interface pending supplier.',portDia=18)
cyl(18,5);cyl(13,24,[0,0,5],'Z','Stem','join');cyl(16,5,[0,0,29],'Z','Lip','join');bore('portDia/2',36,[0,0,-1]);finish(True)
part('C14','M6 captive screw',ss,silver,'Standard M6 outline. Into potted insert. No helical geometry.',grip=20)
cyl(3,'grip',[0,0,'-grip']);cyl(5,6,[0,0,0],'Z','Socket head','join');bore(2.5,4,[0,0,3]);finish()
begin();put('C11');put('C12',0,0,7.5)
for i in pm:put('C13',358*i,0,9)
asm('C10','Cold plate')
part('C21','Inverted compute module',('Compute module effective',.64),coal,'Purchased direct-to-plate accelerator and memory assembly. Mechanical envelope only. Lid down.',stackH=16)
box([150,146,'stackH'],[0,0,'stackH/2']);fillet([[x*75,y*73,8]for x in pm for y in pm],8);finish()
part('C22','Retention bezel',al,gold,'Waterjet and mill. Bonded bezel around interposer. Clamp details pending.',gauge=3)
box([146,142,'gauge'],[0,0,'gauge/2']);fillet([[x*73,y*71,1]for x in pm for y in pm],8)
cut([124,120,6],[0,0,2]);fillet([[x*62,y*60,1]for x in pm for y in pm],5,'Window fillets');finish()
part('C23','Fabric interposer',('PCB assembly effective',1.95),teal,'Routed multilayer HDI interposer, component keepouts pending.',gauge=2.5)
box([122,118,'gauge'],[0,0,'gauge/2']);fillet([[x*61,y*59,1]for x in pm for y in pm],4);finish()
sheet('C24','Optical bridge',('Bridge module effective',1.2),dark,'Purchased mezzanine envelope including lid.',78,54,6)
begin();put('C21');put('C22',0,0,16);put('C23',0,0,16);put('C24',0,0,18.5)
asm('C20','Accelerator cartridge')
sheet('C31','Power spine',('Power blade effective',1.05),copper,'Isolated local converter and power distribution blade, supplier envelope.',656,34,30)
sheet('C32','Fabric rail',('Fabric blade effective',1.08),coal,'Optical and electrical fabric rail, supplier envelope.',656,19,25)
begin();put('C10')
for i in range(4):
 for j in pm:put('C20',(i-1.5)*166,100*j,9)
put('C31',0,0,9)
for j in pm:put('C32',0,188*j,9)
for x,y in corners:put('C14',x,y,9)
asm('C00','Inference sled','10 kW electrical allocation to 8 accelerators with local fabric and conversion.')
begin()
for j in range(10):put('C00',0,(j-4.5)*444)
asm('C01','Compute row')
part('C40','Coolant trunk',al,blue,'Extruded rail. Machine face seal ports on 444 pitch. Ten matched lower ports.',wall=1.6)
box([40,4440,42],[0,0,21]);cut(['40-2*wall',4442,'42-2*wall'],[0,0,21])
for i in range(10):bore(9,4,[0,(i-4.5)*444,-1],'Z','Branch '+str(i+1))
finish(True)
folder='10 Structure'
part('B11','Deck panel',('Honeycomb deck effective',.125),coal,'CFRP sandwich with potted metallic inserts. Route and pot before match drilling.',deckT=32)
box([1880,444,'deckT'],[0,0,'-deckT/2'])
for s in pm:
 for x,y in corners:bore(6,40,[450*s+x,y,1],[0,0,-1],'Insert seat '+str(x+450*s)+' '+str(y))
finish(True)
part('B12','Potted insert',al,silver,'Turn, tap M6, pot flush. Simplified major diameter.',tap=6.1)
cyl(6,32,[0,0,-32]);bore('tap/2',34,[0,0,-33]);finish()
begin();put('B11')
for s in pm:
 for x,y in corners:put('B12',450*s+x,y)
asm('B10','Sled panel')
sheet('B13','Equipment deck',('Honeycomb deck effective',.125),coal,'Bond to longerons. Local hardpoints to be sized.',1880,580,32)
part('B14','Longeron',cf,coal,'Closed moulded beam. Drill from outboard side for load spreaders. Bond hardpoints.',wall=3)
box([60,5800,260],[970,0,0]);cut(['60-2*wall',5802,'260-2*wall'],[970,0,0])
for y in [-2720,2720]:
 for i in pm:
  for k in pm:bore(4.5,6,[995,y+72*i,k*72],'X','Drive mount '+str(y+72*i)+' '+str(k))
finish()
part('B15','End beam',cf,gold,'Insulated box beam. Local hardpoints under thermal manifold.',wall=2.5)
box([1880,100,260],[0,0,0]);cut([1882,'100-2*wall','260-2*wall'],[0,0,0]);finish()
part('B16','Drive backing ring',al,silver,'Bond and shim inside longeron. Tap M8 at assembly. Simplified thread.',wall=11)
cyl(120,'wall',[986,0,0],'X');bore(84,15,[985,0,0],'X');boltPattern(985,14,72,4.1);finish()
part('B17','Drive stud',ss,gold,'M8 nominal socket cap screw. Torque and locking pending.',grip=22)
cyl(4,'grip',['1010-grip',0,0],'X');cyl(6.5,8,[1010,0,0],'X','Head','join');bore(3.1,5,[1014,0,0],'X','Socket envelope');finish()
begin();put('B14');put('B14',0,0,0,180)
for i in range(10):put('B10',0,(i-4.5)*444)
for j in pm:
 put('B15',0,j*2850);put('B13',0,j*2510,-32)
 for i in pm:
  a=0 if i==1 else 180
  put('B16',0,j*2720,0,a);put('S21',i*1000,j*2720,0,a)
  for k in pm:
   for t in pm:put('B17',0,j*2720+k*72,t*72,a)
asm('B00','Primary frame')
folder='40 Thermal'
part('T21','Root transition',('Thermal transition effective',1.2),silver,'Interface package for hoses from exchanger to condenser. Connections pending.',span=80)
box([50,'span',240],[0,'span/2',0]);finish()
begin();put('T21')
for z in [-92,-34,34,92]:put('T14',0,-1240,z,180,[0,1,0])
put('T15',-40,60)
asm('T30','Root knuckle')
folder='50 Services'
part('E11','Pump and exchanger',('Heat exchanger effective',.39),silver,'Supplier envelope for pump and isolated secondary circuit. Two per end. Trunk port stubs only.',caseH=110)
box([840,550,'caseH'],[0,275,'caseH/2']);fillet([[x*420,y,50] for x in pm for y in [0,550]],32)
for i in pm:bore(16,35,[i*358,-1,64],'Y','Primary socket '+str(i))
finish()
part('E12','Terminal base',al,gold,'Machined register. Raceway by vendor.',hub=128)
cyl('hub',14);bore(109,16,[0,0,-1])
for i in range(8):
 t=math.pi*i/4;bore(4.5,16,[118*math.cos(t),118*math.sin(t),-1],'Z','Mount '+str(i+1))
finish(True)
part('E13','Optical head',('Optical head effective',.6),coal,'Optical link terminal envelope. Internal steering, detector and baffle omitted.',aperture=156)
cyl(116,42);cyl(99,145,[0,0,42],'Z','Housing','join');cyl(107,14,[0,0,187],'Z','Rim','join');bore('aperture/2',122,[0,0,80]);finish()
part('E14','Aperture window',('Silica',2.2),'#245FA0','Vendor optical surface, clear aperture model only.',clearD=155.6)
cyl('clearD/2',8);finish()
part('E15','Light trap',al,gold,'Black interior, external thermal wrap. Turn with matte bore.',innerD=164)
cyl(98,22);bore('innerD/2',24,[0,0,-1]);finish()
begin();put('E12');put('E13',0,0,14);put('E14',0,0,94);put('E15',0,0,215)
asm('E10','Optical terminal')
begin();put('E11');put('E10',0,270,110)
asm('E00','End station')
part('E21','Battery module',('Li ion pack effective',1.28),coal,'Purchased pack envelope, four strings. Bosses and vents pending.',depthH=105)
box([520,360,'depthH'],[0,0,'-depthH/2']);fillet([[x*260,y*180,-40] for x in pm for y in pm],24);finish()
part('E22','Power conditioning unit',('PCDU effective',.85),silver,'Supplier case and connector keepout. Four 60 kW channels targeted.',depthH=110)
box([600,354,'depthH'],[0,0,'-depthH/2']);fillet([[x*300,y*177,-40]for x in pm for y in pm],18);finish()
sheet('E23','Pack strap',al,gold,'Formed or bonded thermal strip. Terminations pending.',46,344,2)
part('E24','Momentum wheel',('Wheel effective',1.08),coal,'Vendor interface envelope. Rotor and bearing geometry excluded.',baseR=172)
cyl('baseR',12,[0,0,-12]);cyl(148,112,[0,0,-124],'Z','Rotor chamber','join');cyl(58,15,[0,0,-139],'Z','Hub','join')
for i in range(8):bore(4.5,15,[160*math.cos(i*math.pi/4),160*math.sin(i*math.pi/4),-13],'Z','Flange hole '+str(i))
finish()
part('E25','Flight computer',('Avionics effective',.78),gold,'Rad tolerant command and navigation unit envelope.',caseT=100)
box([425,325,'caseT'],[0,0,'-caseT/2']);fillet([[x*212.5,y*162.5,-40]for x in pm for y in pm],12);finish()
part('E26','Electric propulsion unit',('Propulsion unit effective',.86),coal,'Integrated dry propulsion module placeholder including feed system. Axis and plume study required.',caseT=190)
box([504,374,'caseT'],[0,0,'-caseT/2']);fillet([[x*252,y*187,-40]for x in pm for y in pm],44)
cyl(140,45,[0,0,-235],'Z','Discharge head','join');bore(110,34,[0,0,-236]);cyl(52,28,[0,0,-230],'Z','Central pole','join');finish()
part('E27','Insulator ring',('Ceramic liner',3.7),ice,'Ceramic interface outline.',outerR=105)
cyl('outerR',27);bore(90,30,[0,0,-1]);finish()
part('E28','Canted wheel mount',('Honeycomb deck effective',.125),silver,'Bonded tapered sandwich hardpoint. Cant wheel axes thirty degrees from vehicle Z. Potted bosses pending.',seatW=380)
box(['seatW',380,300],[0,0,150])
cs.append(cmd('solid.move',bodies=[tag],origin=[0,0,0],axis=[0,1,0],angle='30 deg',translate=[0,0,-120],name='Set cant angle'))
cut([850,400,360],[0,0,180],'Face to deck');cut([300,400,560],[335,0,0],'Trim footprint');finish()
begin();put('E28');put('E24',0,0,-120,30,[0,1,0]);asm('E30','Canted wheel')
begin()
for s in pm:
 for x in [-450,450]:
  put('E21',x,s*222,-32)
  for k in pm:put('E23',x+k*163,s*222,-139)
  put('E22',x,s*666,-32)
  put('E30',x,s*1998,-32,{(-450,-1):0,(450,-1):90,(450,1):180,(-450,1):270}[x,s])
 put('E25',0,1110*s,-32);put('E26',0,2510*s,-32);put('E27',0,2510*s,-261)
asm('E20','Service equipment','Mounted under deck. Supplier mass estimates.')
folder='20 Compute'
part('C50','Debris hood',al,silver,'Brake form sheet over die. Nominal bend shown with concentric radii. Adhesive tabs require detail.',gauge=1)
box([676,400,46],[0,0,32])
cut([678,'400-2*gauge','47-gauge'],[0,0,'31.5-gauge/2'],'Inside')
fillet([[0,y*199,54] for y in pm],'4-gauge','Bend radius');fillet([[0,y*200,55]for y in pm],4);finish()
sheet('C51','Shield stiffener',cf,gold,'Bond unidirectional cap strips.',24,382,2)
begin();put('C50')
for k in pm:put('C51',225*k,0,55)
asm('C52','Sled cover')
begin()
for j in range(10):put('C52',0,(j-4.5)*444)
asm('C53','Shield row')
folder='10 Structure'
begin();put('B00')
for s in pm:
 put('C01',s*450);put('C53',s*450)
 for x in [92,808]:put('C40',x*s,0,43)
 for j in pm:put('E00',450*s,2220*j,0,0 if j==1 else 180)
 put('T30',0,s*2900,0,0 if s==1 else 180)
put('E20')
asm('B01','Compute bus','Installed compute, shields, launch frame, trunks, optical terminals and services.')
folder=''
begin();put('B01')
for i in pm:
 for j in pm:
  name='Roll '+('P' if i<0 else 'S')+('A' if j<0 else 'F')
  put('S00',1000*i,2720*j,0,0 if i==1 else 180,at=[1100*i,2720*j,0],j=[name,[i,0,0],[-5,5]])
for i in pm:put('T00',0,2960*i,0,0 if i==1 else 180,at=[-40*i,2960*i,0])
asm('V200','Vesper','Deployed configuration. X roll trim. Radiators locked for operation.')
(tmp/'model.json').write_text(json.dumps(dict(paths={k:str(v)for k,v in paths.items()},meta=meta,tree=tree,stats=stats)))
folder='60 Packaging'
begin()
for i in range(10):
 put('T20',i*80,0,0,180*(i%2),[1,0,0])
 if i<9:put('T15',40+i*80,1300*(-1)**i,0)
asm('L10','Folded bank','End state stack, 80 mm pitch. No latches or hoses.')
part('L11','Roll allocation',('Stow envelope only',8*stats['S10']['kg']*1e6/(math.pi*(260**2-180**2)*5400)),navy,'Packaging volume only. Transfer mass from eight bays. Excludes reel.',rollR=260)
cyl('rollR',5400,[650,-2700,0],'Y');bore(180,5402,[650,-2701,0],'Y');finish()
begin();put('S20');put('L11');put('S24',950,0,0)
asm('L20','Wing pack','Rolled envelope. Actual yoke and tip batten with loose transport placement.')
begin();put('B01')
for k in pm:
 for z in [-750,750]:put('L20',0,0,z,180 if k<0 else 0)
put('L10',1240,0,0,-90,[1,0,0]);put('L10',-1960,0,0,-90,[1,0,0])
asm('L00','Launch fit study','Unmated payloads in transport positions. No dispenser, hold-downs, launch couplers or automatic erection system.')
assert abs(stats['L00']['kg']-stats['V200']['kg'])<.001
(tmp/'model.json').write_text(json.dumps(dict(paths={k:str(v)for k,v in paths.items()},meta=meta,tree=tree,stats=stats)))

