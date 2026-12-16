#version 430
in vec3 v,n,color;
in float group,part;
uniform mat4 mvp,light;
uniform float lift,split,shed,depart;
out vec3 world,N,alb,sh,design;
flat out int tag,piece;
void main(){
 int g=int(round(group));piece=g;tag=int(part+.1);vec3 p=v;N=n;alb=color;design=v;
 if(abs(g)==3){
  float k=sign(group),a=k*shed*.098;
  mat2 turn=mat2(cos(a),-sin(a),sin(a),cos(a));
  p.xy=turn*(p.xy-vec2(2.94*k,-6.15))+vec2(k*(2.94+shed*1.6),-6.15+shed*.31-max(0.,shed-2.02)*2.54);
  N.xy=turn*N.xy;
 }
 if(g==4)p.y-=lift;
 if(g==1)p.y-=split;
 if(g==2)p.y-=depart;
 world=p;sh=(light*vec4(p,1.)).xyz*.5+.5;
 gl_Position=mvp*vec4(p,1.);
}
