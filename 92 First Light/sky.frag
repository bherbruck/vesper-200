#version 430
in vec2 uv;
uniform float t;
uniform vec2 res;
uniform sampler2D rng;
out vec4 frag;
float h(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise(vec2 p){return textureLod(rng,p/256.,0.).r;}
float fb(vec2 p){
 float v=0.,w=.52;for(int i=0;i<7;i++){v+=w*noise(p);p=mat2(1.71,1.18,-1.18,1.71)*p+7.;w*=.5;}return v;
}
void main(){
 vec2 p=(uv-.5)*vec2(1.77778,1.);
 vec3 c;
 if(t<13.){
  float high=t<5.?0.0:(t<8.5?-.15:.17+.107*(t-8.5));
  float y=uv.y+high;
  float sunx=t<5.?.18-.017*t:.77+.025*(t-8.5);
  vec2 sun=vec2((uv.x-sunx)*1.78,y-.17);
  float r=length(sun);
  vec2 co=vec2(p.x-t*.007,y*3.6)+vec2(sunx,0);
  float cloud=fb(co*vec2(2.7,5.7)+fb(co*1.9));
  float stratus=fb(co*vec2(4.,17.)+fb(co*7.)*.95);
  c=mix(vec3(.99,.60,.36),vec3(.089,.196,.32),smoothstep(.02,.74,y));
  c=mix(c,vec3(.022,.048,.12),smoothstep(.59,1.52,y));
  c+=vec3(.39,.24,.18)*exp(-4.*r);
  float cl=smoothstep(.39,.7,cloud*.64+stratus*.36);
  c=mix(c,mix(vec3(.27,.22,.29),vec3(.12,.16,.23),smoothstep(.2,1.,y)),cl*.66);
  c+=vec3(1.,.6,.29)*cl*(1.-cl)*1.4*exp(-r*2.1);
  c+=vec3(1.,.74,.44)*(.65*exp(-r*16.)+.72*exp(-r*5.)+.29*exp(-abs(sun.y)*140.-r*2.));
  c+=vec3(.75,.91,1.)*(1.-smoothstep(.026,.027,r));
  float land=.108+.048*fb(vec2(p.x*13.+sunx*8.,.56));
  if(y<land)c=mix(vec3(.085,.103,.159),vec3(.36,.29,.31),pow(max(y/land,0.),2.))+.013*noise(p*400.);
 }else{
  float alpha=t<17.5?.16:(t<22.5?-.21:(t<27.5?.18:-.148+.009*(t-27.5)));
  float y0=t<17.5?.35-.045*(t-13.):(t<22.5?.27-.013*(t-17.5):(t<27.5?.31-.012*(t-22.5):.21-.002*(t-27.5)));
  vec2 skyuv=p+vec2(t*.012,t*.002);
  c=vec3(.006,.012,.033)+.037*vec3(.24,.45,.82)*fb(skyuv*3.8);
  for(int j=0;j<3;j++){
   vec2 pp=skyuv*(28.+27.*j);
   float a=h(floor(pp));
   if(a>.87){
    vec2 off=fract(pp)-.15-.7*vec2(h(floor(pp)+2.7),h(floor(pp)+6.2));
    float w=length(off)/(28.+27.*j);
    c+=vec3(.74,.86,.99)*pow((a-.87)/.13,4.)*(exp(-w*w*1.8e6)*.85+.12*exp(-w*332.));
   }
  }
  vec2 q=mat2(cos(alpha),sin(alpha),-sin(alpha),cos(alpha))*p+vec2(-.1,2.83+.5-y0);
  float d=length(q)-2.83;
  vec3 air=vec3(.105,.46,1.)*(.61*exp(-abs(d)*36.)+.54*exp(-abs(d)*190.))+vec3(.6,.84,1.)*(.63*exp(-abs(d+.004)*330.));
  if(d<0.){
   vec2 a=vec2(atan(q.x,q.y)*15.+t*.025,sqrt(-d)*8.);
   float z=fb(a*2.6+fb(a*.82)*2.);
   float b=fb(a*7.+z*3.);
   float m=smoothstep(.35,.73,z*.72+b*.28);
   c=mix(vec3(.017,.087,.186),vec3(.55,.68,.8),m*m)*(.48+.52*exp(d*6.));
  }
  c+=air*(.41+.65*exp(-1.4*pow(q.x+.38,2.)))+vec3(.07,.18,.4)*exp(-abs(d)*7.2);
  if(t<17.5)c+=vec3(.055,.139,.28)*exp(-max(0.,d)*3.);
 }
 c+=(h(gl_FragCoord.xy)-.5)*.011;
 frag=vec4(c,1.);
}
