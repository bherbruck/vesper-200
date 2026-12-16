#version 430
uniform vec2 res;
uniform float clock,tilt,pan;
out vec4 frag;
float hash(vec2 p){
 vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fbm(vec2 x){
 float v=0.,a=.55;
 for(int i=0;i<7;i++){v+=a*noise(x);x=mat2(1.69,1.14,-1.14,1.69)*x+11.23;a*=.5;}
 return v;
}
void main(){
 vec2 uv=gl_FragCoord.xy/res;
 vec2 p=(uv-.5)*vec2(1.777778,1.);
 vec2 q=p+vec2(.37*pan,tilt*.16);
 vec3 sky=vec3(.011,.021,.051)+vec3(.032,.055,.088)*pow(max(0.,1.-length(p+vec2(.1,.0))),1.5);
 sky+=.033*vec3(.36,.52,.95)*fbm(q*4.);
 for(int i=0;i<3;i++){
   vec2 u=q*(29.+i*26.);
   vec2 cell=floor(u);float h=hash(cell);
   if(h>.874){
    float r=length(fract(u)-.18-.64*vec2(hash(cell+2.5),hash(cell+7.1)))/(29.+i*26.);
    float k=pow((h-.874)/.126,6.);
    float w=.00047+.00038*k;
    sky+=vec3(.8,.91,1.)*(.16+.75*k)*(exp(-r*r/w/w)+k*.14*exp(-r*360.));
   }
 }
 // Analytic limb and procedural cloud bands on a distant planet.
 vec2 z=p+vec2(-.48+pan*.12,3.2+.07*tilt);
 float d=length(z)-2.86;
 float s=.22+.78*exp(-3.*pow(p.x+.48,2.));
 vec3 atmos=vec3(.09,.42,.91)*(.5*exp(-abs(d)*33.)+.69*exp(-abs(d)*170.));
 atmos+=vec3(.43,.75,.99)*.46*exp(-abs(d+.002)*380.);
 atmos+=vec3(.06,.16,.34)*exp(-abs(d)*7.);
 if(d<0.){
  vec2 st=vec2(atan(z.x,z.y)*10.+.018*clock,sqrt(-d)*5.);
  float c=fbm(st*3.3+fbm(st*1.2)*2.7);
  float b=smoothstep(.41,.8,c);
  sky=mix(vec3(.012,.055,.12),vec3(.34,.48,.67),b*b)*(.55+.45*exp(d*5.));
 }
 sky+=atmos*s;
 sky*=1.-.31*dot(p,p);
 sky+=(hash(gl_FragCoord.xy)-.5)*.012;
 frag=vec4(sky,1.);
}
