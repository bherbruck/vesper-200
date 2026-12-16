"""First Light • original stereo score, launch ambience and mechanical cues."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
D=Path(__file__).parent
S=48000
N=S*52
pi=np.pi
rng=np.random.default_rng(416)
dry=np.zeros((N,2));wet=dry.copy()
def stamp(bus,t,x,amp,pan=0):
 start=round(t*S);n=min(len(x),N-start)
 if n<1:return
 bus[start:start+n]+=amp*x[:n,None]*np.sqrt([1-pan,1+pan])
def freq(n):return 440*2**((n-69)/12)
def T(n):return np.arange(round(S*n))/S
def filt(x,lo,hi):
 b=signal.butter(3,[lo,hi],'bandpass',output='sos',fs=S)
 return signal.sosfilt(b,x)
def noise(t,lo,hi):
 x=filt(rng.standard_normal(len(t)),lo,hi)
 return x/np.std(x)
def wave(t,f,p=0):return np.sin(2*pi*t*f+p)
def ramp(t,a,b):
 x=np.clip((t-a)/(b-a),0,1)
 return x*x*(3-2*x)
def pad(t0,n,dur,level,pan):
 t=T(dur+2.1);f=freq(n)
 env=ramp(t,0,min(dur*.46,1.15))*(1-ramp(t,dur-.24,dur+2.1))
 ph=rng.uniform(0,6.28)
 for k in [-1,1]:
  phase=2*pi*t*f*(1+k*.0023)+.18*wave(t,.24,ph)+ph*k
  a=sum(np.sin(i*phase+ph*.38*i)*i**-1.38 for i in range(1,10))
  stamp(wet,t0,a*env*(.88+.12*wave(t,.31,ph)),level*.56,np.clip(pan+.42*k,-1,1))
def key(t0,n,lev,pan=0,tau=.52):
 t=T(tau*5);f=freq(n)
 x=wave(t,f)+.42*wave(t,2.003*f)*np.exp(-t*3)+.22*wave(t,3.006*f)*np.exp(-t*5)+.09*wave(t,6.01*f)*np.exp(-t*11)
 x*=np.exp(-t/tau)*ramp(t,0,.009)*(1-ramp(t,4.5*tau,5*tau))
 stamp(wet,t0,x,lev,pan)
 stamp(wet,t0+.46875,x,lev*.27,-pan)
 stamp(wet,t0+.9375,x,lev*.135,.54)
def hit(t0,a,tone=54):
 t=T(2.4)
 phase=2*pi*(tone*t+3.1*(1.-np.exp(-24*t)))
 r=np.sin(phase)+.43*np.sin(phase*1.51)+.17*np.sin(phase*2.11)
 x=r*np.exp(-t*3.1)+.42*noise(t,62,349)*np.exp(-t*6.7)+.15*noise(t,480,3500)*np.exp(-t*21.)
 stamp(dry,t0,x*ramp(t,0,.005),a)
 stamp(wet,t0,x*ramp(t,0,.005),a*.46,-.3)
def lock(t0,lev,pan):
 for j in [0,1]:
  t=T(.73)
  x=.6*noise(t,230,4400)*np.exp(-t*62)+.43*noise(t,90,380)*np.exp(-t*16)+sum(.24*wave(t,k*(1+.07*j))*np.exp(-t*(k/70+7))for k in [164,481,985,2340,3352])
  stamp(wet,t0+j*.075,x*ramp(t,0,.002),lev*(1.-j*.51),pan)
def sweep(t0,d,level):
 t=T(d+1.35)
 for k in [-1,1]:
  x=noise(t,450,4900)*.28+noise(t,110,720)*.51
  stamp(wet,t0,x*ramp(t,0,d)**2*(1-ramp(t,d,d+1.25)),level,.75*k)
# Harmonic rhythm opens out at release and rises through deployment.
progression=[
 (0,5,35,[47,54,59,62,66]),(5,5,31,[43,50,59,62,69]),
 (10,2.5,38,[50,57,62,66,69]),(12.5,2.5,33,[45,52,59,61,64]),
 (15,2.5,35,[47,54,59,62,66]),(17.5,2.5,31,[43,50,55,62,69]),
 (20,2.5,38,[50,57,62,66,69]),(22.5,5,33,[45,52,57,62,64]),
 (27.5,2.5,35,[47,54,59,62,66]),(30,2.5,31,[43,50,55,62,69]),
 (32.5,2.5,38,[50,57,62,66,69]),(35,2.5,33,[45,52,57,61,64]),
 (37.5,2.5,35,[47,54,59,62,66]),(40,2.5,31,[43,50,55,62,71]),
 (42.5,2.5,33,[45,52,57,62,64]),(45,5,38,[50,57,62,66,69,76])]
for a,d,b,ns in progression:
 level=.7 if a<12 else .65 if 22<=a<27 else 1. if a<35 else 1.15
 for i,n in enumerate(ns):pad(a+i*.036,n,d,.042*level*(1-.065*i),(-1)**i*.39)
 t=T(d+.45);f=freq(b);env=ramp(t,0,.17)*(1-ramp(t,d-.12,d+.44))
 stamp(dry,a,(wave(t,f)+.27*wave(t,2*f)+.085*wave(t,3*f))*env,.103*level)
 if 10<=a<45 and a!=22.5:
  arp=[0,2,1,3,2,4,1,3]
  for j,n in enumerate(arp):key(a+j*.3125,ns[n]+12,(.033+.017*(j%4==0))*level,.43*np.sin(j*1.6),.236)
 if 27<=a<45 or 10<=a<=20:
  for dt,v in [(0,.129),(.9375,.045),(1.25,.086),(2.1875,.055)]:hit(a+dt,v*level,freq(b))
for a,n,v in [(0.25,74,.068),(1.53,81,.049),(3.15,78,.053),(5,74,.054),(13,73,.065),(15.04,74,.07),(17.52,79,.062),(18.16,81,.07),(20,78,.058),(21.25,76,.065),(23.1,81,.085),(25,74,.061),(26.23,76,.039),(27.5,78,.073),(30,79,.064),(31.56,81,.071),(32.5,86,.08),(35.13,85,.064),(37.5,83,.054),(38.79,81,.04),(40.0,79,.08),(41.55,78,.055),(42.5,76,.075),(43.75,73,.052),(45.05,74,.11),(46.85,81,.065),(48.2,86,.049)]:
 key(a,n,v,.32*np.cos(a),1.03)
for a,v in [(5.14,.26),(6.65,.21),(8.5,.22),(14.56,.17),(18.12,.165),(23.05,.105),(27.5,.20),(35.1,.20),(39,.19),(45,.225)]:hit(a,v,48.)
for a,p in [(4.7,.2),(14.55,-.35),(18.12,.48),(18.18,-.58),(23.05,.05),(27.97,.22),(34.62,-.37),(35.12,.28),(46.15,-.18)]:
 lock(a,.155 if a<24. else .089,p)
for a,d,lev in [(2.,3.1,.044),(11.4,1.5,.034),(16.4,1.7,.038),(21.5,1.42,.021),(25.4,2.1,.026),(32.6,2.4,.025),(37.3,1.7,.02),(42.,3.,.041)]:sweep(a,d,lev)
# Turbulent low-frequency roar, crackle, pad echoes, then a rapid fall to score alone.
t=T(15.)
env=np.interp(t,[0,4.81,5.1,5.42,6.5,6.73,8.48,8.6,10.5,12.7,13.23,15],[.01,.06,.1,1.,.84,1.17,1.,.69,.52,.39,.04,0])
low=.061*noise(t,26,78)+.043*noise(t,77,164)
for k in [-1,1]:
 amp=np.clip(.83+noise(t,2,19)*.21,.28,1.35)
 x=low+.034*noise(t,31,120)+.032*noise(t,127,502)+.016*noise(t,510,1710)
 x+=.014*noise(t,1700,8400)*np.maximum(noise(t,20,75),0)**2
 stamp(dry,0,env*np.tanh(x*amp*3.1)*.4,.85,k*.85)
 stamp(wet,.18,env*x,.28,-k*.87)
for a,d,amp in [(28.4,6.1,.011),(35.2,10.9,.016)]:
 t=T(d)
 x=noise(t,270,1290)*.36+wave(t,215,9*np.sin(2.7*t))*.49+noise(t,980,4680)*.12
 stamp(wet,a,x*ramp(t,0,.7)*(1-ramp(t,d-.65,d)),amp,-.25)
for k in [0,1]:
 t=T(3.7)
 impulse=rng.standard_normal(len(t))*np.exp(-t*1.78)*ramp(t,0,.04)
 impulse=filt(impulse,190,5400)
 impulse/=np.sqrt(np.sum(impulse**2))
 dry[:,k]+=wet[:,k]+signal.fftconvolve(wet[:,k]+wet[:,1-k]*.21,impulse)[:N]*.155
t=T(52)
dry*=((1-ramp(t,48.8,51.98))*ramp(t,0,.21))[:,None]
mix=np.tanh(dry*1.88)*.89
print('peak',np.max(abs(mix)),'RMS',np.sqrt((mix**2).mean()))
wavfile.write(D/'score.wav',S,(mix*32767).astype('int16'))
