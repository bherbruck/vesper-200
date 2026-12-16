"""Vesper 200 - a notional flight. Use python film.py 3 9 18 for previews or python film.py movie."""
import sys,os,time,subprocess as sp,math
from pathlib import Path
import numpy as np, moderngl as gl,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
M=D.parent/'91 Deployment'
sys.path.insert(0,str(M))
movie='movie' in sys.argv
ultra='uhd' in sys.argv
W=3840 if ultra else 1920 if movie else 864
H=W*9//16
ss=1 if ultra else 2
FPS=24
END=52
import deploy as d
ctx=d.ctx
air=ctx.program(vertex_shader=d.tri,fragment_shader=(D/'sky.frag').read_text())
mix=ctx.program(vertex_shader=d.tri,fragment_shader=(D/'mix.frag').read_text())
av=ctx.vertex_array(air,[]);mv=ctx.vertex_array(mix,[])
def vehicle(frag):
 p=ctx.program(vertex_shader=(D/'body.vert').read_text(),fragment_shader=frag)
 return p,ctx.vertex_array(p,[(vb,'3f 3f 3f 1f 1f','v','n','color','group','part')],skip_errors=True)
vb=ctx.buffer(np.load(D/'scenery.npy').tobytes())
body,bv=vehicle((D/'body.frag').read_text())
shade,sv=vehicle('#version 430\nvoid main(){}')
beauty=ctx.texture((W*ss,H*ss),4)
depth=ctx.depth_texture(beauty.size);depth.compare_func=''
scene=ctx.framebuffer([beauty],depth)
label=ctx.texture((W,H),4)
out=ctx.simple_framebuffer((W,H))
rng=np.random.default_rng(717)
tex=ctx.texture((256,256),1,rng.integers(0,256,(256,256),dtype=np.uint8).tobytes())
fog=ctx.texture3d((96,96,96),1,rng.integers(0,256,(96,96,96),dtype=np.uint8).tobytes())
def font(f,n):
 return ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',int(n))
art=Image.new('RGBA',(1536,1536))
da=ImageDraw.Draw(art)
da.text((768,766),'VESPER',fill='white',anchor='mm',font=font('segoeuib',247))
for j in range(3):da.rectangle((665+77*j,488-48*j,708+77*j,575),fill='white')
da.text((768,1000),'2   0   0',fill='white',anchor='mm',font=font('consolab',160))
mark=ctx.texture(art.size,4,art.tobytes());mark.build_mipmaps()
body['mark']=5
air['rng']=4
for i,k in enumerate(['beauty','zbuf','caption','fog']):mix[k]=i
def sm(t,a,b):
 u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3.-2.*u)
def mat(a):return a.T.astype('f').tobytes()
norm=d.norm
def projection(eye,target,scale,roll,up,offset=0):
 v=eye-target;D=np.linalg.norm(v);v=v/D
 h=norm(np.cross(up,v));u=np.cross(v,h)
 c=math.cos(roll);s=math.sin(roll)
 A=np.eye(4);A[:3,:3]=np.array([c*h-s*u,s*h+c*u,v]);A[:3,3]=-A[:3,:3]@eye
 far=1500.;near=.15
 B=np.zeros((4,4));B[0,0]=2*D/scale;B[1,1]=B[0,0]*W/H
 B[2,2]=-(far+near)/(far-near);B[2,3]=-2*far*near/(far-near);B[3,2]=-1;B[0,2]=-offset
 return B@A
def choose(t):
 lift=3.25*max(0,t-6.65)**2
 split=3.4*max(0,t-14.55)+2.35*max(0,t-14.55)**2
 shed=max(0,t-18.12)*1.31
 depart=max(0,t-23.05)*2.23
 if t>=17.5:split=500.
 if t>=22.5:shed=40.
 if t>=27.5:depart=200.
 if t>=13:lift=500.
 return lift,split,shed,depart
def pose(t,end,L):
 lift,*_=choose(t)
 up=[0,1,0];offset=0;roll=0
 if t<5:
  u=t/5
  tar=[0,-22.1,0];rel=[-19+49*u,-24,117-u*14];sc=156-15*u;offset=.289
 elif t<8.5:
  u=(t-5)/3.5
  tar=[0,-56.5-.05*lift,0];rel=[3.5-9*u,-3.,24+u*7];sc=23+u*13;roll=.036
 elif t<13:
  u=(t-8.5)/4.5
  tar=[0,-28.-u*3,0];rel=[30-56*u,-24-66*u,126.];sc=164-34*u;roll=-.03-u*.23
 elif t<17.5:
  u=(t-13)/4.5
  tar=[0,-24.+u*9,0];rel=[42-u*39,21,132];sc=121-34*u;roll=-.94
 elif t<22.5:
  u=(t-17.5)/5
  tar=[0,-.5,0];rel=[15-u*19,7.,42];sc=47.+32*u;roll=-.74
 elif t<27.5:
  u=(t-22.5)/5
  tar=[0,-2+u*2,0];rel=[-13+u*6,9+u*1,20];sc=24.-u*5.3;roll=-1.01-.38*u
 else:
  up=[0,0,1]
  if t<35.:
   u=(t-27.5)/7.5
   tar=[0,0,0];sc=max(16.2,end[1]*3.64+10);rel=d.direction(65-13*u,23+16*u)*sc*2.8;roll=.28
  elif t<39.:
   u=(t-35)/4
   tar=[1.39+L-.97,-2.62,0];sc=8.+u*5.;rel=d.direction(38+26*u,24+16*u)*sc*2.7
  else:
   u=(t-39)/13
   tar=[0,0,-.1];sc=107.-10*sm(t,39,46)+24*sm(t,45,49);rel=d.direction(48-20*u,32+11*u)*sc*3.5;roll=-.1-.04*u;offset=.287*sm(t,45,49)
 tar=np.array(tar,dtype=float);eye=tar+rel
 if t>5 and t<13:
  tar+=np.random.default_rng(round(t*120)).normal(0,1,3)*sm(t,5,6)*sc*.0014
 return projection(eye,tar,sc,roll,up,offset),eye,tar,sc
fonts={}
last=None
def overlay(t):
 global last
 cue=None
 for a,b,k,title,sub in [
  (0,4.95,0,'Vesper 200','O R B I T A L   A I     /     C O N C E P T   F I L M'),
  (13.2,17.35,1,'Stage separation','01    /    ASCENT'),
  (17.68,22.35,2,'Fairing release','02    /    PAYLOAD REVEAL'),
  (22.74,27.32,3,'Free flight','03    /    SPACECRAFT SEPARATION'),
  (27.68,34.82,4,'Radiator deployment','04    /    20 LEAVES'),
  (35.12,38.93,5,'Solar rollout','05    /    FOUR WINGS'),
  (40.3,45.7,6,'80.02 m span','06    /    DEPLOYED'),
  (46.55,52,7,'Vesper 200','2 0 0   k W     /     I N F E R E N C E   T A R G E T')]:
  if a<=t<=b:cue=(k,title,sub,round(sm(t,a,a+.63)*(1.-sm(t,b-.45,b))*255))
 if cue==last and t!=0:return
 last=cue
 img=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(img);q=W/1920
 def txt(x,y,v,f,sz,col,opacity):
  key=f,sz
  if key not in fonts:fonts[key]=font(f,sz*q)
  dr.text((x*q,y*q),v,font=fonts[key],fill=(*col,opacity),anchor='lm')
 if cue:
  k,title,sub,alpha=cue
  if k in (0,7):
   y=370 if k==0 else 395
   if k==0:
    for j in range(3):dr.rectangle(((102+j*17)*q,(y-82-9*j)*q,(111+j*17)*q,(y-53)*q),fill=(119,245,228,alpha))
   txt(98,y,sub,'consolab',22,(106,243,229),alpha)
   txt(90,y+87,title,'segoeuil',109,(247,251,255),alpha)
   if k==7:txt(99,y+200,'SOLIDCRAFT    +    GPT ASTRA','consolab',26,(186,210,233),alpha)
  else:
   txt(87,914,sub,'consolab',24,(110,238,224),alpha)
   txt(83,968,title,'segoeui',49,(250,252,255),alpha)
 label.write(img.tobytes())
def render(t):
 lift,split,shed,depart=choose(t)
 power=sm(t,5.12,5.83)*(1-sm(t,14.1,14.75))*(1+.045*math.sin(t*49.))
 f=d.ease(t,28.3,34.6);L=.30+38.14*d.ease(t,35.1,46.15)
 tr,end=d.hinges(f)
 vp,eye,target,sc=pose(t,end,L)
 sun=norm(np.array([.77,.48,.41]) if t<13. else np.array([.59,.36,.98]))
 if t>=27.5:sun=norm(np.array([.58,-.46,.98]))
 showShip=t>=17.5
 showLV=t<27.5
 matS=d.ortho(sun,target,max(12.,min(142.,sc*1.46)))
 if showLV:
  for prog in [body,shade]:
   for k,v in zip(['lift','split','shed','depart'],[lift,split,shed,depart]):prog[k]=v
  shade['mvp'].write(matS);body['mvp'].write(mat(vp));body['light'].write(matS)
  body['eye']=eye;body['sun']=sun;body['atmo']=float(t<13);body['lightUp']=power
 if showShip:
  for prog in [d.depth,d.main]:
   prog['openLen']=L;prog['fold'].write(tr.tobytes())
  d.depth['mvp'].write(matS);d.main['mvp'].write(mat(vp))
  d.main['light'].write(matS);d.main['sun']=sun;d.main['eye']=eye
 d.shadow.use();d.shadow.clear();ctx.enable(gl.DEPTH_TEST)
 if showLV:sv.render()
 if showShip:d.v2.render()
 scene.use();scene.clear();ctx.disable(gl.DEPTH_TEST)
 air['t']=t;tex.use(4);av.render(vertices=3)
 d.ds.use(0);mark.use(5);ctx.enable(gl.DEPTH_TEST)
 if showLV:bv.render()
 if showShip:d.v1.render()
 ctx.disable(gl.DEPTH_TEST)
 overlay(t)
 out.use()
 for i,v in enumerate([beauty,depth,label,fog]):v.use(i)
 mix['invVP'].write(mat(np.linalg.inv(vp)));mix['eye']=eye;mix['t']=t;mix['lift']=lift;mix['power']=power
 mv.render(vertices=3)
 return out.read(components=3)
def encode():
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 path=D/('Vesper 200 - First Light'+(' 4K' if ultra else '')+'.mp4')
 proc=sp.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(D/'score.wav'),'-vf','vflip,scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-threads','12','-crf','18','-c:a','aac','-b:a','256k','-movflags','+faststart',str(path)],stdin=sp.PIPE)
 a=time.time()
 for i in range(FPS*END):
  if 35.1<=i/FPS<39.:
   layers=[np.frombuffer(render((i+e)/FPS),dtype='uint8') for e in [-.12,0.,.12]]
   data=((layers[0].astype('uint16')+layers[1]+layers[2])//3).astype('uint8').tobytes()
  else:data=render(i/FPS)
  proc.stdin.write(data)
  if i%96==0:print(i/FPS,round(time.time()-a,2),flush=True)
 proc.stdin.close();assert not proc.wait()
if __name__=='__main__':
 if movie:encode()
 else:
  for a in sys.argv[1:]:
   if a=='uhd':continue
   Image.frombytes('RGB',(W,H),render(float(a)),'raw','RGB',0,-1).save(D/('frame'+a+'.png'))
