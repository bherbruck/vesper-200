#version 430
in vec2 uv;
out vec4 frag;
uniform sampler2D beauty,zbuf,caption;
uniform sampler3D fog;
uniform float t,lift,power;
uniform mat4 invVP;
uniform vec3 eye;
uniform vec2 res;
float noise(vec3 p){return textureLod(fog,p/96.,0.).r;}
float fb(vec3 p){return .53*noise(p)+.26*noise(p*2.23)+.135*noise(p*4.89)+.075*noise(p*10.21);}
float h(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
void main(){
 vec2 p=uv*2.-1.;
 vec3 c=texture(beauty,uv).rgb;
 float shake=h(gl_FragCoord.xy);
 if(t>=5.&&t<22.5){
  float depth=texture(zbuf,uv).r;
  vec4 pt=invVP*vec4(p,depth*2.-1.,1.);
  vec3 diff=pt.xyz/pt.w-eye;
  float ma=length(diff); vec3 dir=diff/ma;
  vec3 col=vec3(0.);
  float vis=1.;
  if(t<13.){
   float nearP=max(0.,(-33.-eye.z)/dir.z);
   float farP=(34.-eye.z)/dir.z;
   float dt=(nearP-farP)/72.;
   float smokeT=max(t-5.,0.);
   for(int i=0;i<72;i++){
    float l=farP+dt*(float(i)+shake);
    if(l>ma ||vis<.007)break;
    if(l<=0.)continue;
    vec3 s=eye+dir*l;
    float rr=length(s.xz),below=-s.y-58.6;
    float r=rr/(2.05+.071*max(0.,below));
    float pad=s.y+lift+65.;
    float ctr=max(0.,min(smokeT*5.-1.,42.));
    float envelope=length(vec2(max(rr-ctr,0.),pad-1.7))/min(1.35+smokeT*1.73,16.);
    float glow=exp(-.074*abs(below-1.)-.37*rr);
    if(below> -10.)col+=vis*power*glow*.046*dt*vec3(1.,.54,.19);
    if(below>0.&&r<2.6){
     float tu=fb(vec3(s.xz*.98,(below-29.*t)*.21));
     float segment=sin(below*1.52+tu*5.);
     float m=1.-smoothstep(.38,1.29,r-.47*(tu-.48)+.034*segment);
     float j=clamp((tu*.88+.64)*exp(-below*.022),0.,1.);
     float a=1.-exp(-m*power*dt*2.6);
     col+=vis*a*(vec3(1.31,.4,.055)+vec3(1.,1.,1.18)*m*j);
     vis*=1.-a;
    }
    if(envelope<1.78){
     vec3 q=vec3(s.x,pad,s.z);
     q.xz-=q.xz/max(rr,1.)*smokeT*3.;
     q.y-=smokeT*1.85;
     float n=fb(q*.39+noise(q*.1)*2.);
     float cloud=smoothstep(.08,.72,n*1.52-.8*envelope-.085)*smoothstep(.02,.65,smokeT);
     float shine=clamp(.26+.030*pad+.66*(n-.53)+.05*s.x,0.,1.);
     vec3 shade=mix(vec3(.15,.147,.19),vec3(.89,.85,.78),shine);
     shade+=power*vec3(1.,.45,.08)*exp(-rr*.14-abs(pad-5.)*.06)*1.66;
     float a=1.-exp(-dt*cloud*.59);
     col+=vis*a*shade;vis*=1.-a;
    }
   }
   c=c*vis+col;
  }else{
   float along=-dot(eye.xz,dir.xz)/dot(dir.xz,dir.xz);
   vec3 at=eye+along*dir;
   float below=-at.y-58.8;
   float r=length(at.xz);
   if(below>0.&&along<ma+1.&&t<14.8){
    float plume=exp(-r*r/pow(2.1+below*.24,2.))*(1.-smoothstep(14.1,14.8,t));
    c+=vec3(1.,.51,.22)*plume*(.87+noise(at*.62-vec3(0,t*16.,0.)))*exp(-.032*below);
   }
   if(t>16.1&&at.y< -19.8&&along<ma+.1){
    float f=-at.y-19.8;
    c+=vec3(.55,.75,1.)*exp(-r*r/pow(1.32+f*.32,2.)-f*.07)*smoothstep(16.1,16.4,t)*1.57*(1.-smoothstep(21.15,22.1,t));
   }
  }
 }
 c=clamp(c,0.,1.);c*=1.-.104*dot(p,p);
 c=(c-.5)*1.045+.505;
 c+=(shake-.5)*.014;
 vec4 q=texture(caption,vec2(uv.x,1.-uv.y));
 if(t>13.&&t<46.)c=mix(c,vec3(.01,.024,.043),.92*(1.-smoothstep(.05,.29,uv.y))*(1.-smoothstep(.17,.49,uv.x)));
 c=mix(c,q.rgb,q.a);
 frag=vec4(c*smoothstep(0.,1.12,t)*(1.-smoothstep(50.5,52.,t)),1.);
}
