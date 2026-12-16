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
   p.xz=s*tr.xy+m*(v.xz-s*vec2(.97+(j%2==0?-.04:.04),.62+2.6*j));
   N.xz=m*n.xz;
 }else if(i==22){
   float d=clamp(abs(v.x)-1.39,0.,38.44);
   float h=v.z;
   if(tag==10)h*=smoothstep(0.,.36,openLen-d);
   p.z=h;
   if(d>openLen){
     // Arc-length winding. Remaining surface density sets the current roll radius.
     float b=(.26*.26-.18*.18)/(2.*38.14);
     float R=sqrt(.18*.18+2.*b*(38.44-openLen));
     float r=sqrt(.18*.18+2.*b*(38.44-d));
     float angle=2.*(d-openLen)/(r+R);
     float cs=cos(angle),sn=sin(angle);
     float tip=0.;
     p.x=a*(1.39+openLen+(r+h)*sn+tip*cs);
     p.z=-R+(r+h)*cs-tip*sn;
     N.x=cs*n.x+sn*n.z*a;
     N.z=-sn*n.x*a+cs*n.z;
   }
 }
 if(i==23){
   float R=sqrt(.18*.18+(.26*.26-.18*.18)*(38.44-openLen)/38.14);
   p.x+=a*(openLen-38.44);p.z+=.18-R;
 }
 world=p;sh=(light*vec4(p,1.)).xyz*.5+.5;
 gl_Position=mvp*vec4(p,1.);
}
