import sys,math
sys.argv=['poster','movie','continuous']
import deploy as d
import numpy as np
from PIL import Image
def still(t,tag):
 f=d.render(t,clean=True)
 Image.frombytes('RGB',(d.W,d.H),f,'raw','RGB',0,-1).save(d.D/(tag+'.png'))
still(0,'stowed')
still(28,'extended')
orig=d.view
def rotate(eye,target,sz,fov):
 A=np.frombuffer(orig(eye,target,sz,fov),'f').reshape(4,4).T
 a=-.19
 c,s=math.cos(a),math.sin(a)
 B=np.array([[c,-s*9/16,0,.395],[s*16/9,c,0,.01],[0,0,1,0],[0,0,0,1]])
 return (B@A).T.astype('f').tobytes()
d.view=rotate
d.camera=lambda *args:(35,41,[0,0,0],121,3.4)
still(28,'hero')
