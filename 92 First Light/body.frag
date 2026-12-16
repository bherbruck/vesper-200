#version 430
uniform vec3 eye,sun;
uniform float lightUp,lift,atmo;
uniform sampler2DShadow shadowMap;
uniform sampler2D mark;
in vec3 world,N,alb,sh,design;
flat in int tag,piece;
out vec4 frag;
float stripe(float v,float w){float d=fwidth(v);return 1.-smoothstep(w-d*.5,w+d*.5+.0001,abs(fract(v+.5)-.5));}
void main(){
 vec3 V=normalize(eye-world),A=alb,n=normalize(N);
 if(dot(n,V)<0.)n=-n;
 float nl=max(0.,dot(n,sun)),nv=max(.001,dot(V,n)),lit=0.;
 if(nl>0.){
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
    lit+=texture(shadowMap,sh+vec3(vec2(i,j)*.00018,-.00013-.00042*(1.-nl)));
  lit*=.111111;
 }
 float glint=0.;
 if(tag==1){
   float p=atan(design.x,design.z),u=p*3.81972,y=design.y;
   A*=1.-.14*stripe(y/1.44,.003)-.064*stripe(u,.003);
   A*=.99+.01*cos(floor(u)*92.);
   A*=1.-.22*stripe(y/1.44-.017,.003)*stripe(u*14.,.09);
   if(abs(piece)==3&&abs(y)<5.5){
    vec2 t=vec2((p-.29)*.52+.5,.5-y*.166);
    if(all(greaterThan(t,vec2(0.)))&&all(lessThan(t,vec2(1.))))A=mix(A,vec3(.03,.12,.21),texture(mark,t).a);
   }
   if(piece==1&&y< -22.&&y> -37.) {
    vec2 t=vec2((-y-29.5)/11.+.5,.5-p*.395);
    if(all(greaterThan(t,vec2(0.)))&&all(lessThan(t,vec2(1.))))A=mix(A,vec3(.04,.13,.24),texture(mark,t).a);
   }
 }
 if(tag==2)A*=.87+.12*stripe(design.y*11.,.3);
 vec3 Li=mix(vec3(1.54,1.57,1.63),vec3(2.,.94,.39),atmo);
 vec3 ambient=mix(vec3(.104,.145,.22),vec3(.19,.266,.44),atmo)*(.79+.21*n.y);
 vec3 c=pow(A,vec3(2.2))*(ambient+nl*lit*Li);
 vec3 H=normalize(V+sun);
 c+=lit*Li*(pow(max(dot(H,n),0.),72.)*.55+pow(max(dot(H,n),0.),9.)*.09);
 c+=vec3(.13,.2,.36)*pow(1.-nv,3.)*(.29+.42*n.y+.39*atmo);
 float dd=length(world-vec3(0,-60,0));
 c+=vec3(1.,.27,.043)*lightUp*(.11+A)*min(2.,122./(1.+dd*dd));
 if(tag==3)c=A*2.4;
 if(tag==4)c=vec3(1.,.77,.28)*lightUp*6.;
 c=max(c,vec3(0.));
 c=clamp(c*(1.8*c+.13)/(c*(1.61*c+.63)+.22),0.,1.);
 c=pow(c,vec3(.4545));
 c=mix(c,vec3(.51,.48,.51),atmo*smoothstep(40.,180.,length(eye-world))*.53);
 frag=vec4(c,1.);
}
