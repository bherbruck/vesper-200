"""Vesper 200 deployment film. Run with 'python deploy.py movie' or preview specific seconds."""
from pathlib import Path
from math import cos, sin, pi, radians
import os,sys,subprocess,time
import moderngl as gl
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import imageio_ffmpeg
D=Path(__file__).resolve().parent
movie='movie' in sys.argv
continuous='continuous' in sys.argv
W=(3840 if continuous else 1920) if movie else 960
H=W*9//16
FPS=30;END=16 if continuous else 22
ss=2
ctx=gl.create_standalone_context(require=430)
g=np.load(D/'geometry.npz')
buf=ctx.buffer(g['verts'].tobytes());idx=ctx.buffer(g['ind'].tobytes())
main=ctx.program(vertex_shader=(D/'flight.vert').read_text(),fragment_shader=(D/'flight.frag').read_text())
depth=ctx.program(vertex_shader=(D/'flight.vert').read_text(),fragment_shader='#version 430\nvoid main(){}')
tri='#version 430\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}'
sky=ctx.program(vertex_shader=tri,fragment_shader=(D/'space.frag').read_text())
flat=ctx.program(vertex_shader=tri,fragment_shader="""#version 430
in vec2 uv;
uniform sampler2D viewTex,layer;
out vec4 frag;
void main(){
 vec3 p=texture(viewTex,uv).rgb;
 vec4 q=texture(layer,vec2(uv.x,1.-uv.y));
 float edge=1.-smoothstep(.0,.235,uv.y);
 float top=smoothstep(.74,.976,uv.y);
 float sides=smoothstep(.1,.44,abs(uv.x-.52));
 float base=1.-smoothstep(.09,.32,uv.y);
 float side=1.-smoothstep(.28,.5,uv.x);
 float shade=max(.98*top*min(1.,sides*1.65), max(edge*.55,base*side*.96));
 p=mix(p,vec3(.008,.019,.04),shade);
 frag=vec4(mix(p,q.rgb,q.a),1.);
}""")
skyA=ctx.vertex_array(sky,[]);flatA=ctx.vertex_array(flat,[])
def vao(prog):
 return ctx.vertex_array(prog,[(buf,'3f 3f 3f 1f 1f','v','n','color','link','part')],idx,skip_errors=True)
v1=vao(main);v2=vao(depth)
shsize=4096
ds=ctx.depth_texture((shsize,shsize));ds.repeat_x=ds.repeat_y=False;ds.compare_func='<=';ds.filter=gl.LINEAR,gl.LINEAR
shadow=ctx.framebuffer([],ds)
sceneTex=ctx.texture((ss*W,ss*H),4);sceneTex.filter=gl.LINEAR,gl.LINEAR
scene=ctx.framebuffer([sceneTex],ctx.depth_renderbuffer(sceneTex.size))
labelTex=ctx.texture((W,H),4)
output=ctx.simple_framebuffer((W,H))
flat['viewTex']=1;flat['layer']=2
sky['res']=sceneTex.size
main['texel']=1/shsize
def norm(x):return x/np.linalg.norm(x)
def direction(h,e):
 h=radians(h);e=radians(e)
 return np.array([sin(h)*cos(e),-cos(h)*cos(e),sin(e)])
def basis(d):
 h=norm(np.cross([0,0,1],d));return np.array([h,np.cross(d,h),d])
def view(d,target,scale,strength=1.):
 A=np.eye(4);A[:3,:3]=basis(d);A[:3,3]=-A[:3,:3]@target
 # finite, long-lens perspective with the target at unit w
 P=np.diag([2/scale,2*W/(scale*H),-1/(strength*scale),1.])
 P[3,2]=-1/(strength*scale)
 return (P@A).T.astype('f').tobytes()
def ortho(d,target,scale):
 A=np.eye(4);A[:3,:3]=np.diag([2/scale,2/scale,-1/70])@basis(d);A[:3,3]=-A[:3,:3]@target
 return A.T.astype('f').tobytes()
def ease(t,a,b):return .5-.5*cos(pi*np.clip((t-a)/(b-a),0.,1.))
def hinges(f):
 alpha=(1-f)*pi/2
 x=-.04;y=2.96
 frame=[]
 for j in range(10):
  th=alpha*(-1)**j if j else 0
  frame.append((x,y,cos(th),sin(th)))
  x,y=x+.08*(-1)**j*cos(th)-2.6*sin(th),y+2.6*cos(th)+.08*(-1)**j*sin(th)
 return np.array(frame,dtype='f'),(x,y)
def camera(t,L,tr,end):
 if continuous:
  u=t/16
  return 70-45*u,28+12*u*u,[0,0,-.18],17.4+1.99*L,3.9
 if t<3.1:
  return 69-3*t,29+2*t,[.22,-.27,-.4],19.5+.28*t,3.4
 if t<5.6:
  u=(t-3.1)/2.5
  return 40+23*u,11+16*u,[1.39+L-.85,-2.88,0],7.8+u*3.1,1.45
 if t<10.6:
  u=(t-5.6)/5
  return 12+u*14,35+u*7,[0,0,-.45],66+u*34,2.7
 if t<14.9:
  u=(t-10.6)/4.3
  return 52+u*24,33+u*9,[.94,5.56+(end[1]-5.56)*.44,0],15+u*9.,1.95
 if t<18.3:
  u=(t-14.9)/3.4
  return 67-12*u,26-6*u,[0,0,-.55],92+u*2,3.5
 u=(t-18.3)/3.7
 return 36-10*u,34+4*u,[0,0,-.6],98-5*u,3.6

fonts={}
def overlay(t,L,r):
 img=Image.new('RGBA',(W,H),(0,0,0,0));draw=ImageDraw.Draw(img)
 q=W/1920
 a=(234,245,255);b=(103,228,220);m=(161,190,215)
 def text(x,y,s,size,face='M',col=a,anchor='la',opacity=1.):
  k=(size,face)
  if k not in fonts:
   f={'M':'consola','D':'consolab','L':'segoeuil','B':'segoeuib','R':'segoeui'}[face]
   fonts[k]=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',round(size*q))
  draw.text((round(x*q),round(y*q)),s,font=fonts[k],fill=(*col,round(255*opacity)),anchor=anchor,stroke_width=0)
 def rect(x,y,w,h,col):
  draw.rectangle((round(x*q),round(y*q),round((x+w)*q),round((y+h)*q)),fill=col)
 for i in range(3):rect(72+13*i,71-6*i,7,22+6*i,b)
 text(132,61,'VESPER   /   200',31,'D')
 text(1848,68,'SOLIDCRAFT   +   GPT ASTRA',23,'M',m,'ra')
 if t<3.1:
  headline='Orbital inference';label='00    /    DEPLOYMENT CONCEPT';value='200 kW';note='COMPUTE TARGET'
 elif t<10.6:
  headline='Solar rollout';label='01    /    FOUR FLEXIBLE WINGS';value=f'{L/38.4*100:.0f}%';note='BLANKET EXTENSION'
 elif t<18.3:
  headline='Radiator deployment';label='02    /    TWO CONCERTINA BANKS';value=f'{r*100:.0f}%';note='HINGE TRAVEL'
 else:
  headline='Vesper 200';label='03    /    DEPLOYED CONFIGURATION';value='79.74 m';note='SOLAR SPAN'
 text(74,882,label,23,'D',b);text(72,913,headline,65,'B')
 text(1848,895,value,56,'B',a,'ra');text(1848,977,note,21,'D',m,'ra')
 rect(74,1024,1772,2,(110,157,183,125));rect(74,1023,max(1,1772*t/END),4,b)
 for tt in [3.1,10.6,18.3]:rect(74+1772*tt/END,1018,2,13,a)
 return img
def render(t,clean=False):
 L=38.4*ease(t,1.95,10.1)
 f=ease(t,10.85,18.05)
 if continuous:
  L=38.4*ease(t,.85,8.7)
  f=ease(t,7.1,14.15)
  clean=True
 tr,end=hinges(f)
 h,e,target,scale,dist=camera(t,L,tr,end)
 eye=direction(h,e);target=np.array(target)
 su=norm(np.array([.58,-.46,.98]))
 ls=max(12.,min(99.,scale*1.8));sm=ortho(su,target,ls)
 mat=view(eye,target,scale,dist)
 for prog in (main,depth):
  prog['openLen']=L;prog['fold'].write(tr.tobytes())
 depth['mvp'].write(sm)
 main['mvp'].write(mat);main['light'].write(sm)
 main['sun']=su;main['eye']=target+eye*dist*scale
 shadow.use();shadow.clear();ctx.enable(gl.DEPTH_TEST);v2.render()
 scene.use();scene.clear();ctx.disable(gl.DEPTH_TEST)
 sky['clock']=t;sky['tilt']=radians(e);sky['pan']=radians(h);skyA.render(vertices=3)
 ds.use(0);ctx.enable(gl.DEPTH_TEST);v1.render();ctx.disable(gl.DEPTH_TEST)
 sceneTex.use(1);labelTex.use(2);output.use()
 if clean:
  if t==0 or not movie:labelTex.write(bytes(W*H*4))
 else:labelTex.write(overlay(t,L,f).tobytes())
 flatA.render(vertices=3)
 return output.read(components=3)
def encode():
 dst=D/('Vesper 200 - Continuous 4K.mp4' if continuous else 'Vesper 200 - Unfurling.mp4')
 writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','vflip,scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','10','-crf','15','-preset','fast','-movflags','+faststart',str(dst)],stdin=subprocess.PIPE)
 start=time.time()
 for i in range(FPS*END):
  if not continuous and 3.1*FPS<=i<5.6*FPS:
   samples=[np.frombuffer(render((i+s*.105)/FPS),'uint8') for s in (-1.5,-.5,.5,1.5)]
   frame=samples[0].astype('uint16')
   for sub in samples[1:]:frame+=sub
   writer.stdin.write(((frame+2)>>2).astype('uint8').tobytes())
  else:writer.stdin.write(render(i/FPS))
  if i%60==0:print(i,round(time.time()-start,2),flush=True)
 writer.stdin.close();assert writer.wait()==0
if __name__=='__main__':
 if movie:encode()
 else:
  for tt in sys.argv[1:]:
   if tt=='continuous':continue
   pixels=render(float(tt))
   Image.frombytes('RGB',(W,H),pixels,'raw','RGB',0,-1).save(D/('view'+tt+'.png'))

