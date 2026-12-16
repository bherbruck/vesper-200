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
   if 'T00 Radiator bank:' in obj:
    i=re.search(r'T20 Folding radiator leaf:(\d+)',obj) or re.search(r'T15 Hinge pin:(\d+)',obj)
    id=int(i.group(1))+10*int('bank:2' in obj)
   elif p in ['S11','S12','S13','S14']:id=-1;dropped+=1
   elif p=='S24':id=21
   objs.append(obj)
   typ={'T13':1,'T12':2,'C50':3,'S24':4,'E14':5,'S23':6,'E15':4,'T14':4,'B15':4,'C51':4}.get(p,0)
   attr=[*colors[p],id,typ]
  elif line.startswith('f ') and id>=0:
   f.append(line[2:].replace('//',' '));k.append(attr)
 assert len(objs)==2796 and dropped==768
 v=np.array(v,dtype='f')*.001;n=np.array(n,dtype='f')
 idx=np.fromstring(''.join(f),dtype='i',sep=' ').reshape(-1,2)-1
 mesh=np.column_stack([v[idx[:,0]],n[idx[:,1]],np.repeat(np.array(k,'f'),3,axis=0)])
 for i in [1,2,10,11,20,21]:
  q=mesh[mesh[:,9]==i,:3];print(i,q.min(axis=0),q.max(axis=0))
 # A continuous deformable web with the S10 module pitch. Separate narrow edge tapes.
 x=np.linspace(0,38.4,3073,dtype='f')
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
 vertices=np.concatenate([mesh,*offsets])
 indices=np.concatenate([np.arange(len(mesh),dtype='u4'),*ind])
 print('triangles',len(indices)//3)
 np.savez(D/'geometry.npz',verts=vertices,ind=indices)
if __name__=='__main__':build()

