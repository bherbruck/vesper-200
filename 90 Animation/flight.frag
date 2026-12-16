#version 430
in vec3 world,N,alb,sh;
in vec2 local;
flat in int tag;
out vec4 frag;
uniform vec3 eye,sun;
uniform sampler2DShadow shadowMap;
uniform float texel,stage;
float lineGrid(vec2 v,float w){
 vec2 dd=max(fwidth(v),vec2(.00001)), d=abs(fract(v+.5)-.5);
 vec2 a=(1.-smoothstep(vec2(w)-.5*dd,vec2(w)+.6*dd,d))*(1.-smoothstep(vec2(.26),vec2(.6),dd));
 return max(a.x,a.y);
}
void main(){
 vec3 E=normalize(eye-world),L=sun,normal=normalize(N);
 if(dot(E,normal)<0.)normal=-normal;
 float nl=max(0.,dot(normal,L)),nv=max(0.,dot(normal,E));
 float fres=pow(1.-nv,4.);
 float light=0.;
 if(nl>.0){
   for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
    light+=texture(shadowMap,sh+vec3(vec2(i,j)*texel*.85,-texel*(.25+1.1*sqrt(max(0.,1.-nl*nl))/max(.2,nl))));
   }
   light/=9.;
 }
 vec3 base=alb;
 float metal=.68,rough=.34;
 if(tag==1) base=vec3(.46,.56,.65);
 if(tag==2){base=vec3(.84,.89,.93);metal=.35;rough=.5;}
 if(tag==4){base=vec3(1.,.62,.18);rough=.24;}
 if(tag==5){base=vec3(.07,.39,.80);rough=.15;}
 if(tag==6)base=vec3(.17,.225,.285);
 if(tag==9||tag==10)base=vec3(.46,.56,.64);
 if(tag==8){
   vec2 tile=local/vec2(1.20,1.34);
   float cells=lineGrid(tile*vec2(10.,12.),.018);
   float edge=lineGrid(tile,.009);
   float rail=lineGrid(vec2(tile.x/4.,tile.y/4.),.004);
   float gold=1.-smoothstep(.002,.003+fwidth(tile.y),abs(fract(tile.y+.5)-.5));
   float k=fract(sin(dot(floor(tile),vec2(82.17,19.86)))*8421.);
   base=mix(vec3(.035,.135,.34),vec3(.085,.28,.58),.2+.53*k);
   base+=vec3(.2,.34,.38)*cells;
   base=mix(base,vec3(.018,.036,.075),edge);
   base=mix(base,vec3(.83,.54,.21),gold*.66);
   base=mix(base,vec3(.44,.52,.64),rail*.65);
   if(local.y<.04||local.y>5.36)base=vec3(.17,.25,.32);
   metal=.29;rough=.24;
 }
 vec3 H=normalize(E+L),R=reflect(-E,normal);
 float spec=pow(max(0.,dot(normal,H)),2./(rough*rough*rough));
 float lamp=pow(max(0.,dot(R,normalize(vec3(-.48,.72,.44)))),14.);
 float sky=pow(.5+.5*R.z,2.);
 vec3 color=pow(base,vec3(2.2))*(vec3(.26,.38,.58)*(.6+.4*normal.z)+light*nl*vec3(1.36,1.27,1.15));
 color+=vec3(.30,.52,.84)*(.17*sky+.64*lamp)*mix(vec3(.094),base,metal);
 color+=vec3(1.,.95,.87)*mix(vec3(.48),base,metal)*(2.4*light*spec);
 color+=vec3(.15,.31,.57)*fres*(.4+.6*sky);
 if(tag==8) color+=vec3(.004,.016,.045)*(1.-nv);
 color=clamp((color*(1.6*color+.13))/(color*(1.45*color+.64)+.15),.0,1.);
 frag=vec4(pow(color,vec3(1./2.16)),1.);
}
