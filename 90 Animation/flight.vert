#version 430
uniform mat4 mvp, light;
uniform float openLen;
uniform vec4 fold[10];
in vec3 v,n,color;
in float link,part;
out vec3 world,N,alb,sh;
flat out int tag;
out vec2 local;
void main(){
 vec3 p=v; N=n; alb=color; tag=int(part+.1);
 int i=int(link+.1);
 float a=sign(v.x);
 local=vec2(abs(v.x)-1.39,abs(v.y)-.02);
 if(i>0 && i<=20){
   float s=i<=10?-1.:1.;
   int j=(i-1)%10;
   vec4 tr=fold[j];
   mat2 m=mat2(tr.z,tr.w,-tr.w,tr.z);
   p.xy=s*tr.xy+m*(v.xy-s*vec2((j%2==0?-.04:.04),2.96+2.6*j));
   N.xy=m*n.xy;
 }else if(i>=21){
   float d=clamp(abs(v.x)-1.39,0.,38.4);
   float h=v.z;
   if(tag==10)h*=smoothstep(0.,.36,openLen-d);
   p.z=h;
   if(d>openLen){
     // Arc-length winding. Remaining surface density sets the current roll radius.
     float b=(.26*.26-.128*.128)/(2.*38.4);
     float R=sqrt(.128*.128+2.*b*(38.4-openLen));
     float r=sqrt(.128*.128+2.*b*(38.4-d));
     float angle=2.*(d-openLen)/(r+R);
     float cs=cos(angle),sn=sin(angle);
     float tip=max(0.,abs(v.x)-39.79);
     p.x=a*(1.39+openLen+(r+h)*sn+tip*cs);
     p.z=-R+(r+h)*cs-tip*sn;
     N.x=cs*n.x+sn*n.z*a;
     N.z=-sn*n.x*a+cs*n.z;
   }
 }
 world=p;sh=(light*vec4(p,1.)).xyz*.5+.5;
 gl_Position=mvp*vec4(p,1.);
}
