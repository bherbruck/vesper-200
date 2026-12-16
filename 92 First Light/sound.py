"""First Light · conform the Higgsfield score and licensed cues to a locked 52-second picture.
Run once per delivery with fresh authorized effects for that video. See README.md.
"""
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
from pathlib import Path
import subprocess as sp, imageio_ffmpeg,sys
S=48000
N=52*S
ff=imageio_ffmpeg.get_ffmpeg_exe()
def decode(p):
 return np.frombuffer(sp.check_output([ff,'-v','error','-i',str(p),'-ar',str(S),'-ac','2','-f','f32le','-']),'f').reshape(-1,2).astype(float)
def gain(d):return 10**(np.array(d)/20)
def ramp(t,start,end):
 u=np.clip((t-start)/(end-start),0,1)
 return u*u*(3-2*u)
def master(x):
 x=signal.sosfilt(signal.butter(2,24,'highpass',fs=S,output='sos'),x,axis=0)
 # Linked stereo peak control with short lookahead and a gradual return
 pk=ndimage.maximum_filter1d(abs(x).max(axis=1),int(.065*S))
 reduction=np.minimum(1.,gain(-1.9)/np.maximum(pk,.00001))
 g=ndimage.uniform_filter1d(reduction,round(.041*S))
 return x*g[:,None]
def output(path,x):
 print(path.name, 'Peak dB',round(20*np.log10(abs(x).max()),2),'RMS dB',round(10*np.log10(np.mean(x*x)),2))
 assert abs(x).max()<=.91
 wavfile.write(path,S,(x*32767).round().astype('int16'))
def render(folder,version,source):
 music=decode(source)[:N]
 assert len(music)==N
 t=np.arange(N)/S
 music*=gain(np.interp(t,[0,3,5,10,11.6,12.8,14.8,17,20,23.5,25.8,27,34,39,46,47.5,50,52],
 [14,13,10,7,6,1.4,2,4,2,5,4,2.4,2,1,.25,0,2,0]))[:,None]
 music*=((1-ramp(t,51,52))*ramp(t,0,.21))[:,None]
 if version=='web':output(folder/'music-only.wav',master(music*gain(.52)))
 # Reduce music only under dense launch effects and the separation beats.
 duck=np.interp(t,[0,4.7,5.7,9.9,12.7,13.65,14.52,15.33,17.5,18.1,19.3,22.62,23.05,23.55,34.7,35.1,36,52],
 [0,0,-2.4,-2,-.8,0,-3,0,0,-2.9,0,0,-2.3,0,0,-1.3,0,0])
 bus=music*gain(duck[:,None])
 fx={key:decode(folder/(version+'-'+key+'.mp3')) for key in ('blast','sweep','lock','servo')}
 def cue(key,at,off=0,dur=99,speed=1,db=0,pan=0,hz=16000):
  x=fx[key][round(off*S):round((off+dur)*S)]
  if speed!=1:x=signal.resample_poly(x,100,round(100*speed),axis=0)
  x=signal.sosfilt(signal.butter(3,hz,'lowpass',fs=S,output='sos'),x,axis=0)
  p=round(S*at)
  u=np.arange(len(x))/S
  edge=ramp(u,0,.009)*(1-ramp(u,u[-1]-.095,u[-1]))
  if key=='blast':edge*=1-ramp(u,6.05,7.86)
  bus[p:p+len(x)]+=x*gain(db)*edge[:,None]*np.sqrt([1-pan,1+pan])
 cue('blast',4.82,db=-5.9,hz=12500)
 cue('sweep',5.48,speed=.89,db=-10,hz=415)
 cue('sweep',13.33,speed=.86,db=-5.9,hz=840)
 cue('lock',14.36,5.53,.97,.56,-1.4,-.19,1170)
 cue('lock',14.56,1.92,.9,.72,-4,.1,980)
 cue('sweep',17.08,db=-6.4,pan=-.33,hz=3600)
 cue('sweep',17.22,speed=.83,db=-9.6,pan=.44,hz=1810)
 cue('lock',17.91,1.92,.98,.66,-1,-.33,2150)
 cue('lock',18.01,8.95,.88,.81,-3,.42,1850)
 cue('lock',22.82,5.53,.98,.69,-2,-.1,1800)
 cue('sweep',21.93,speed=.95,db=-10.2,hz=700)
 cue('servo',28.23,.99,1,.49,-7,-.35,1700)
 cue('servo',29.16,2.13,1.12,.51,-8,.34,1490)
 cue('lock',34.41,1.92,.94,.66,-4,.22,1980)
 cue('servo',35.1,0,.92,.44,-4,-.42,2410)
 cue('servo',36.72,2.13,1.13,.39,-4,.38,1860)
 cue('sweep',37.57,speed=.72,db=-9,hz=3650)
 cue('lock',45.88,5.52,.9,.68,-5,0,1400)
 output(folder/(version+'-mix.wav'),master(bus*gain(.52)))
if __name__=='__main__':
 render(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
