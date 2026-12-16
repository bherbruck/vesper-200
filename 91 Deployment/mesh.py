"""Convert the native mixed OBJ into render buffers in metres, retaining the hinge groups."""
import numpy as np, re, pathlib
D=pathlib.Path(__file__).parent
def build():
 colors={}
 for l in open(D/'ship.mtl'):
  if l.startswith('newmtl'):part=l.split()[1][:3]
  if l.startswith('Kd '):colors[part]=[float(k) for k in l.split()[1:]]
 v=[];n=[];f=[];k=[];objs=[];dropped=0
 for line in open(D/'ship.obj'):
  if line.startswith('v '):v.append(line.split()[1:])
  elif line.startswith('vn '):n.append(line.split()[1:])
  elif line.startswith('o '):
   obj=line[2:].strip();p=obj[:3];id=0
   if 'T20 Folding radiator leaf:' in obj:
    j=int(re.search(r'T20 Folding radiator leaf:(\d+)',obj).group(1));id=j+10 if j<=10 else j-10
   elif obj.startswith('T15 Hinge pin (2)'):
    j=int(obj.split('Bank pivot:')[1].split(')')[0]) if 'Bank pivot:' in obj else 1
    id=j+10 if j<=9 else j-9
   elif p=='Web':id=-1;dropped+=1
   elif 'S20 Rotating yoke:' in obj or p in ['S22','S23','S25','S26']:id=21
   elif p in ['T11','T12','T13'] or obj=='T14 Hinge ear (2)':id=11
   objs.append(obj)
   typ={'T13':1,'T12':2,'C50':3,'S24':4,'E14':5,'S23':6,'E15':4,'T14':4,'B15':4,'C51':4}.get(p,0)
   attr=[*colors[p],id,typ]
  elif line.startswith('f ') and id>=0:
   f.append(line[2:].replace('//',' '));k.append(attr)
 assert len(objs)==2042 and dropped==16
 v=np.array(v,dtype='f')*.001;n=np.array(n,dtype='f')
 idx=np.fromstring(''.join(f),dtype='i',sep=' ').reshape(-1,2)-1
 mesh=np.column_stack([v[idx[:,0]],n[idx[:,1]],np.repeat(np.array(k,'f'),3,axis=0)])
 for i in [1,2,10,11,20,21]:
  q=mesh[mesh[:,9]==i,:3];print(i,q.min(axis=0),q.max(axis=0))
 # Verify all twenty knuckle groups and all four spars, including the unnamed first instance.
 for i in range(1,21):
  q=mesh[mesh[:,9]==i,:3]; z=(1 if i>10 else -1)*(1.92+2.6*((i-1)%10))
  assert abs((q[:,2].max()+q[:,2].min())/2-z)<.02 and np.ptp(q[:,1])>5.43, (i,z,q.min(axis=0),q.max(axis=0))
 for a in [-1,1]:
  for b in [-1,1]:
   q=mesh[(mesh[:,10]==6)&(mesh[:,0]*a>0)&(mesh[:,1]*b>0)]
   assert np.all(q[:,9]==21) and abs(max(abs(q[:,0]))-1.39)<1.e-5 and abs(max(abs(q[:,1]))-5.42)<1.e-5
 # A continuous deformable web with the S10 module pitch. Separate narrow edge tapes.
 x=np.linspace(0,38.44,4097,dtype='f')
 offsets=[];ind=[]
 for a in [-1,1]:
  for b in [-1,1]:
   for y,z,typ in [([-2.7,2.7],[0,0],8),([-2.7,-2.64],[-.0006,-.0006],9),([2.64,2.7],[-.0006,-.0006],9),([-2.698,-2.698],[0,-.07],10),([2.698,2.698],[0,-.07],10)]:
    m=np.zeros((len(x)*2,11),'f')
    m[:,0]=a*(1.39+x.repeat(2));m[:,1]=2.72*b+np.tile(y,len(x));m[:,2]=np.tile(z,len(x))
    if typ==10:m[:,4]=np.sign(y[0])
    else:m[:,5]=1
    m[:,9:]=[22,typ]
    ii=np.arange(len(x)-1)[:,None]*2+np.array([0,1,3,0,3,2])[None,:]
    ind.append((ii.ravel()+len(mesh)+sum(map(len,offsets))).astype('u4'));offsets.append(m)
   # Winding mandrel, flanges and bearing boss envelope
   for y1,y2,r1,r2 in [(-2.634,2.634,.18,.18),(-2.634,-2.634,.016,.18),(2.634,2.634,.016,.18),(-2.694,-2.634,.016,.016),(2.634,2.694,.016,.016)]:
    t=np.linspace(0,2*np.pi,129)
    m=np.zeros((258,11),'f')
    m[:,0]=a*(39.83+np.cos(t).repeat(2)*np.tile([r1,r2],129));m[:,1]=2.72*b+np.tile([y1,y2],129);m[:,2]=-.18+np.sin(t).repeat(2)*np.tile([r1,r2],129)
    if y1==y2:m[:,4]=np.sign(y1)
    else:m[:,3]=a*np.cos(t).repeat(2);m[:,5]=np.sin(t).repeat(2)
    m[:,6:9]=[.55,.67,.78] if y1!=y2 else [1.,.69,.24]
    m[:,9:]=[23,0]
    ii=np.arange(128)[:,None]*2+np.array([0,1,3,0,3,2])[None,:]
    ind.append((ii.ravel()+len(mesh)+sum(map(len,offsets))).astype('u4'));offsets.append(m)
 vertices=np.concatenate([mesh,*offsets])
 indices=np.concatenate([np.arange(len(mesh),dtype='u4'),*ind])
 print('triangles',len(indices)//3)
 np.savez(D/'geometry.npz',verts=vertices,ind=indices)
if __name__=='__main__':build()
