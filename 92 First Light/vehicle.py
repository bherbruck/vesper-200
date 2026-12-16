"""Exterior art for the launch visualization. Dimensions set for framing around the CAD payload."""
import numpy as np
from math import pi,cos,sin
from pathlib import Path
import trimesh as tm
D=Path(__file__).resolve().parent
mesh=[]
ice=(.9,.93,.98);gray=(.42,.49,.55);dark=(.102,.15,.215);black=(.042,.06,.08);bright=(.29,.91,.86);metal=(.6,.65,.69);gold=(.9,.52,.2);light=(1.,.78,.45)
def put(pts,nrm,col,part=0):
 x=np.empty((len(pts),11),'f')
 x[:,:3]=pts;x[:,3:6]=nrm;x[:,6:9]=col;x[:,9]=group;x[:,10]=part
 mesh.append(x)
def box(c,size,col,part=0,mat=None):
 m=tm.creation.box(extents=size)
 if mat is not None:m.apply_transform(mat)
 put(m.triangles.reshape(-1,3)+c,m.face_normals.repeat(3,axis=0),col,part)
def bar(a,b,r,col,part=0):
 a=np.array(a);b=np.array(b)
 box((a+b)/2,[r,r,np.linalg.norm(a-b)],col,part,tm.geometry.align_vectors([0,0,1],b-a))
def lathe(shape,col,part=0,angle=(0,2*pi),offset=[0,0,0],N=96):
 th=np.linspace(*angle,N+1)
 c,s=np.cos(th),np.sin(th)
 for (a,b),(x,y) in zip(shape,shape[1:]):
  pts=np.array([[a*c,b+0*c,a*s],[x*c,y+0*c,x*s]]).transpose(0,2,1).reshape(-1,3)
  ix=(np.arange(N)[:,None]+np.array([0,N+1,1,1,N+1,N+2])).flatten()
  normal=np.stack([c*(y-b),c*0+a-x,s*(y-b)],axis=-1)
  normal/=max(np.hypot(a-x,y-b),.0001)
  put(pts[ix]+offset,np.tile(normal,(2,1))[ix],col,part)
def drum(r,y,h,col,part=0,offset=[0,0,0],N=88):
 lathe([(0,y),(r,y),(r,y+h),(0,y+h)],col,part,offset=offset,N=N)
def ring(r,y,h,col,part=0):
 lathe([(r-.08,y),(r,y),(r,y+h),(r-.08,y+h)],col,part)
def fair():
 global group
 for side in [-1,1]:
  group=side*3
  path=[(2.95,-6.15),(2.95,6.)]+[(.03+2.92*cos(t),6+7*sin(t)) for t in np.linspace(.05,pi/2,45)]+[(.001,13.)]
  span=(-pi/2,pi/2) if side>0 else (pi/2,1.5*pi)
  lathe(path,ice,1,span)
  inner=[(max(.001,r-.145),y-.10*max(0,(y-6)/7)) for r,y in path]
  lathe(inner[::-1],gray,2,span)
  lathe([inner[0],path[0]],dark,0,span)
  for k in [-1,1]:
   for i in range(len(path)-1):
    a=np.array([[0,y,k*r] for r,y in (path[i],path[i+1],inner[i],inner[i+1])])
    put(a[[0,1,2,2,1,3]],[-side,0,0],metal)
   box((side*.022,-.07,2.947*k),(.045,12.15,.016),gray)
  for y in np.arange(-5.92,5.91,.54):
   lathe([(2.801,y),(2.773,y),(2.773,y+.027),(2.801,y+.027)],metal,0,span)
  for y in [-5.9,-5.75,5.91]:lathe([(2.955,y),(2.955,y+.037)],dark,0,span)
def ship():
 global group
 group=2
 lathe([(0,-17.5),(2.36,-17.5),(2.42,-17),(2.42,-7.65),(2.95,-6.7),(2.95,-6.16),(0,-6.16)],ice,1)
 for y in [-16.95,-7.7,-6.68,-6.42,-6.26]:ring(2.97 if y>-6.72 else 2.44,y,.056,dark)
 ring(2.438,-16.19,1.05,dark);ring(2.45,-16,.08,bright)
 drum(2.32,-6.16,.27,dark);drum(1.325,-5.89,.1,gold)
 for i in range(12):
  a=i*pi/6;b=(i+1)*pi/6
  bar((1.19*cos(a),-5.79,1.19*sin(a)),(.855*cos(b),-2.98,.855*sin(b)),.071,metal)
  bar((1.19*cos(a),-5.79,1.19*sin(a)),(.855*cos(a),-2.98,.855*sin(a)),.071,gray)
 drum(.92,-3.05,.15,gold)
 lathe([(1.35,-19.9),(.96,-18.6),(.67,-17.43)],gray)
 drum(1.34,-19.88,.12,dark)
 group=1
 lathe([(0,-58),(2.6,-58),(2.45,-56.5),(2.45,-21),(2.48,-21),(2.48,-17.5),(2.38,-17.5),(2.38,-21),(0,-21)],ice,1)
 for y in [-57.3,-55.6,-53.,-43.6,-38.,-22.3,-18.1]:ring(2.49,y,.064,gray)
 ring(2.515,-21.,3.49,dark);ring(2.525,-21,.16,bright);ring(2.49,-55.3,1.89,dark)
 for i in range(9):
  x,z=(1.65*cos(i*pi/4),1.65*sin(i*pi/4)) if i<8 else (0,0)
  lathe([(.63,-59.),(.55,-58.55),(.29,-57.9)],gray,offset=[x,0,z],N=32)
  drum(.61,-58.98,.1,light,4,[x,0,z],24)
 for a in [.2,2.8,4.35]:
  x,z=2.45*cos(a),2.45*sin(a)
  bar([x,-54,z],[x,-21,z],.17,metal)
  for y in np.arange(-53,-21,.92):box([x,y,z],[.215,.055,.215],gray)
 fair()
def pad():
 global group
 group=4
 box([0,-68,0],[300,.4,200],dark)
 for i in [-1,1]:
  box([i*5,-63.,0],[4.6,10,15],dark)
  box([i*5.2,-58,0],[5,.35,16],metal)
  for h in range(3):
   box([i*5,-61-h*2.4,7.55],[4.6,.36,.01],gray)
  for x in [-1,1]:
   for j in range(20):
    y=-67+j*4
    A=lambda k,q,t:[-10+3.5*k,y+t,-3+3.5*q]
    bar(A(i,x,0),A(i,x,4),.435,gray)
    bar(A(i,x,0),A(-i,x,4),.19,metal)
    bar(A(i,x,0),A(i,-x,4),.15,gray)
    bar(A(i,x,0),A(-i,x,0),.28,dark)
    bar(A(i,x,0),A(i,-x,0),.26,dark)
    if j%3==0:box(A(i,x,.28),[.21,.18,.21],light,3)
 for j in range(20):
  y=-67+j*4
  box([-10,y,-3],[7.85,.2,7.85],gray)
  for x in [-13.85,-6.15]:
   bar([x,y+.85,-6.8],[x,y+.85,.8],.052,gold)
  for z in [.79,-6.79]:
   for v in [.54,.88]:bar([-13.8,y+v,z],[-6.2,y+v,z],.048,gold)
   for x in np.arange(-13.8,-6.1,1.25):bar([x,y,z],[x,y+.88,z],.045,gold)
  if j%2==0:box([-9.65,y+3.88,1],[2.2,.12,.12],light,3)
 for i in range(9):drum(.135+(i%3)*.06,-67,79,metal if i%2 else dark,offset=[-11.8+i*.49,0,-2],N=12)
 for x in [-12,-8]:
  bar([x,13,-3],[x,21,-3],.14,gray);box([x,21,-3],[.19,.3,.19],[1,.1,.04],3)
 for h in [-53,-38,-17,-8,4]:
  box([-4.94,h,-.8],[3.8,.39,2.3],gray)
  for z in [-1.9,.3]:
   box([-4.95,h+1,z],[3.8,.11,.095],gold)
   for x in range(4):bar([-6.8+x,h,z],[-5.8+x,h+1,z],.075,gray)
 for x in [-48,-31,26,38,68]:
  z=-20-abs(x)
  for i in [-1,1]:bar([x+i*1.8,-68,z],[x,-12,z],.26,dark)
  for y in range(-64,-12,3):
   d=(-12-y)/31.
   bar([x-d,y,z],[x+d-.095,y+3,z],.15,gray);bar([x+d,y,z],[x-d+.095,y+3,z],.15,gray)
  bar([x,-12,z],[x,-5,z],.14,dark);box([x,-5,z],[.3,.3,.31],light,3)
 for x in [-68,-54,-40,27,52,76]:
  drum(5.,-68,14,metal,offset=[x,0,-65])
  for h in [-65,-59,-55]:drum(5.05,h,.32,dark,offset=[x,0,-65])
if __name__=='__main__':
 ship();pad()
 data=np.concatenate(mesh)
 print('Vehicle and pad triangles',len(data)//3)
 np.save(D/'scenery.npy',data)
