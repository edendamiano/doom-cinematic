// Crownfall | procedural sky, atmosphere, ray fans, sparks and spectral bloom.
// Coordinates are projected from the 3D camera on every frame by cinema.py.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;
using U=unsigned char;
struct C{
 float r=0,g=0,b=0;
 C operator+(C a)const{return {r+a.r,g+a.g,b+a.b};}
 C operator-(C a)const{return {r-a.r,g-a.g,b-a.b};}
 C operator*(C a)const{return {r*a.r,g*a.g,b*a.b};}
 C operator*(float a)const{return {r*a,g*a,b*a};}
 C& operator+=(C a){r+=a.r;g+=a.g;b+=a.b;return *this;}
};
struct P{float x,y,p;};
using Buf=vector<C>;
constexpr float PI=3.141592654f;
inline float sat(float x){return max(0.f,min(1.f,x));}
inline float sm(float a,float b,float x){float k=sat((x-a)/(b-a));return k*k*(3-2*k);}
inline float sq(float x){return x*x;}
inline float ga(float x){return expf(-x*x);}
inline float lerp(float a,float b,float x){return a+(b-a)*x;}
inline C mix(C a,C b,float x){return a+(b-a)*x;}
inline float frac(float x){return x-floorf(x);}
inline float rnd(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return float(x&65535u)/65535.f;}
inline float noiseCell(int i,int j){return rnd(i*421391U+j*61033U+253U);}
inline float noise(float x,float y){
 int u=int(floorf(x)),v=int(floorf(y));float a=sm(0,1,x-u),b=sm(0,1,y-v);
 return lerp(lerp(noiseCell(u,v),noiseCell(u+1,v),a),lerp(noiseCell(u,v+1),noiseCell(u+1,v+1),a),b);
}
float clouds(float x,float y,float t,int n=5){
 float z=0,amp=.552f;
 for(int j=0;j<n;++j){
  z+=amp*noise(x+.045f*t*(j%2?1:-1),y+.031f*t);
  float xx=x*1.76f+y*1.23f,yy=y*1.76f-x*1.23f;
  x=xx+11.7f;y=yy-3.9f;amp*=.486f;
 }return z;
}
C fetch(const Buf& b,int w,int h,float x,float y){
 x=max(0.f,min(x,float(w)-1.001f));y=max(0.f,min(y,float(h)-1.001f));
 int i=int(x),j=int(y),k=j*w+i;
 return mix(mix(b[k],b[k+1],x-i),mix(b[k+w],b[k+w+1],x-i),y-j);
}
void soften(Buf& b,Buf& tmp,int w,int h,int rx,int ry){
 const float xnorm=1.f/(2*rx+1),ynorm=1.f/(2*ry+1);
 for(int j=0;j<h;j++){
  auto src=b.data()+j*w;auto dst=tmp.data()+j*w;C acc=src[0]*float(rx+1);
  for(int x=1;x<=rx;++x)acc+=src[x];
  for(int i=0;i<w;++i){dst[i]=acc*xnorm;acc+=src[min(w-1,i+rx+1)]-src[max(0,i-rx)];}
 }
 vector<C> col(w);for(int i=0;i<w;i++)col[i]=tmp[i]*float(ry+1);
 for(int j=1;j<=ry;++j)for(int i=0;i<w;i++)col[i]+=tmp[j*w+i];
 for(int j=0;j<h;j++){
  auto lo=tmp.data()+max(0,j-ry)*w,hi=tmp.data()+min(h-1,j+ry+1)*w;auto dst=b.data()+w*j;
  for(int i=0;i<w;i++){dst[i]=col[i]*ynorm;col[i]+=hi[i]-lo[i];}
 }
}
const C jade{.116f,1.f,.536f},ice{.207f,.643f,1.f},sun{1.f,.649f,.246f},silver{.846f,.934f,1.f};
struct Air{C sky;float fog;float shaft;};
struct Sky{
 int f;float time,aurora,dawn,storm,ox,oy,shift,turn;
 Sky(int i):f(i),time(i/24.f){
  aurora=sm(119,181,i)*(1-sm(339,355,i));dawn=sm(345,358,i);
  storm=.92*ga((i-80)/3.f)+.384*ga((i-112)/7.f)+.32*ga((i-225)/13.f);
  shift=0;turn=0;
  if(i<56){turn=.129;shift=-.00177*i;}
  else if(i<96){turn=.521;shift=(i-55)*.00271;}
  else if(i<160){turn=-.14;shift=-.00387*(i-96);}
  else if(i<216){turn=.218;shift=.00246*(i-160);}
  else if(i<288){turn=.159;shift=-.00138*(i-216);}
  else if(i<336){turn=.569;shift=.00373*(i-288);}
  else if(i<400){turn=1.304;shift=-.001536*(i-336);}
  else{turn=-.419;shift=-.00096*(i-400);}
  ox= .801+shift;oy=.394+.088*sin(time*.712);
  if(i>=216&&i<288){ox=.726f+shift;oy=.364-.034*sin(time*2.1);}
  if(i>=336){ox=.476-shift*.39;oy=.174;}
 }
 Air skyAt(float u,float v){
  float x=u*2.35294f,y=v;
  float drift=(x-shift*1.62)+turn;
  float q=clouds(1.837*drift+.17*time,3.944*y,time),warp=clouds(3.61*drift,-1.39*y+q*.7,time,4);
  float n=clouds(drift*3.14+.37*q-.068*time,5.121*y+warp*.81,time,6);
  float solar=sqrt(sq((u-ox)*2.353)+sq((v-oy)*.891));
  float ray=atan2f((u-ox)*2.35294f,.314+v-oy);
  float shaft=(.24+.61*noise(25*ray+time*.428,2.4)+.195*noise(61*ray,3.411+.163*time))*ga(solar*1.17);
  float hot=ga(solar*1.9)*(.185+.864*sm(.76,.24,n))+.896*ga(solar*8.31);
  C cold=mix({.081,.111,.146},{.024,.092,.093},aurora);
  C mid=mix({.354,.449,.541},{.241,.544,.479},aurora);
  C lit=mix({.987,.569,.272},{.891,.912,.458},aurora*.515);
  cold=mix(cold,{.389,.347,.276},dawn);
  mid=mix(mid,{.723,.648,.522},dawn);
  lit=mix(lit,{1.,.893,.624},dawn);
  float cloud=sm(.79,.295,.51*n+.49*q);
  C sky=mix(cold,mid,cloud*(.194+.63*sm(.0,.884,y)));
  sky+=lit*((.694-.391*dawn)*hot+.144*shaft+.061*sm(.46,.94,y));
  sky+=ice*(storm*(.647*cloud+.44*hot+.047));
  // Breaks in the storm reveal the dim disc of an eclipse.
  if((f>=96&&f<160)||(f>=288&&f<336)){
   float r=solar/.246f;
   sky=mix(sky,cold*.347f,sm(1.01,.987,r)*sm(.671,.357,n));
   sky+=mix(sun,jade,aurora)*(.59*ga((r-1)*71)+.117*ga((r-1)*6));
  }
  // Multiple independently moving layers of receding crags.
  for(int l=0;l<3;l++){
   float p=(drift+turn-l*shift*.095)*(.92+.349*l);
   float b=.856+.084*l-.312*abs(u-.5)-.309*(clouds(p*4.326,10.125*l,0,5)-.449)-.034*noise(p*142,l);
   float dist=y-b;
   float coverage=sm(-.009f,.004f,dist)*(1-.81*dawn);
   sky=mix(sky,mix(cold*.549,mid,.57*(2-l)/3.f)+lit*(.056*hot),coverage);
  }
  float fog=sm(.476,1.195,y)*sm(.214,.778,n+.155*(warp-.5))+.052*shaft+.04*storm;
  return {sky,fog,shaft};
 }
};
void shine(Buf& b,int w,int h,float u,float v,C col,float power,float rad,float streak){
 if(power<=.001||rad<=.05||u<-.25||v<-.5||u>1.25||v>1.5)return;
 float x=u*w,y=v*h,r=rad*h/408.f,rx=max(2.7f*r,r*streak*2),ry=r*2.43;
 int x1=max(0,(int)(x-rx)),x2=min(w,(int)(x+rx+1)),y1=max(0,(int)(y-ry)),y2=min(h,(int)(y+ry+1));
 for(int j=y1;j<y2;j++)for(int i=x1;i<x2;i++){
  float dx=(i-x)/r,dy=(j-y)/r,q=dx*dx+dy*dy;
  float a=expf(-1.16f*q)*.24f+.41f*expf(-10.3f*q)+.68f*expf(-67*q);
  if(streak>0&&abs(dy)<.59)a+=.557f*ga(dy*r*.856)*ga(dx/streak)+.191f*ga(dy*8.88)*ga(dx/(.64*streak));
  b[j*w+i]+=col*(power*a);
 }
}
void filament(Buf& b,int w,int h,float x,float y,float a,float length,float rad,C col){
 float sn=sinf(a),cs=cosf(a),maxx=length*abs(cs)+2.6*rad,maxy=length*abs(sn)+2.6*rad;
 int x1=max(0,(int)(x-maxx)),x2=min(w,(int)(x+maxx+1)),y1=max(0,(int)(y-maxy)),y2=min(h,(int)(y+maxy+1));
 for(int j=y1;j<y2;j++)for(int i=x1;i<x2;i++){
  float dx=i-x,dy=j-y,along=dx*cs+dy*sn,across=cs*dy-sn*dx;
  float u=along/length;if(abs(u)>1)continue;
  float a=expf(-1.85f*sq(across/rad))*(1-abs(u));b[j*w+i]+=col*a;
 }
}
void shower(Buf& b,int w,int h,Sky sky,P *ptr){
 int f=sky.f;float t=sky.time,scale=h/408.f;
 float storm=sm(84,126,f)*(1-sm(278,355,f)),light=sm(343,361,f);
 float cast=sm(154,196,f)*(1-sm(326,352,f));
 for(int j=0;j<365;j++){
  float x0=rnd(j*19+332),y0=rnd(j*49+343),z=rnd(j*51+341),sz=.284+z*z;
  float speed=.069+.181*sz,flow=sin(1.041*t+31*z);
  float u=frac(x0+(.064+.011*flow)*t*sz+sky.shift*sz*.371),v=frac(y0-t*speed+.028*flow);
  float a=.163+.7*rnd(7333*j);a*=sm(0,.108,v)*sm(1,.886,v)*(.46+.49*flow);
  float radius=.531+1.42*powf(z,6);
  if(z>.906){radius+=1.41;a*=.34;}
  if(j%3!=0)a*=.083+.77*cast+.59*light;
  if(j%2==1&&f<99)a*=.123;
  C shade=j%7==1?ice:mix(sun,jade,(j%5<2)?cast:.031);
  float length=(1.68+4.1*storm+2.31*light)*radius;
  filament(b,w,h,u*w,v*h,-1.143+.354*flow,length*scale,radius*scale,shade*a);
 }
 // Travelling curtains of rain, outside the sunlit court.
 if(f<347){
  for(int j=0;j<430;j++){
   float z=rnd(j*37+345),depth=.25+z*z;
   float u=frac(rnd(j*23+33)-t*.233*depth+.092*sky.shift),v=frac(rnd(j*7+84)+t*1.643*depth);
   filament(b,w,h,u*w,v*h,1.891+.034*sin(t),depth*(4.84+9.71*z)*scale,(.391+z*.52)*scale,ice*((.011+.049*storm)*(.816+.46*z)));
  }
 }
 // Bursts leave a ballistic cone of embers centred on a measured articulation.
 int marks[]={112,131,183,209,252,276,324,352,371,439};
 int attr[]={2,2,0,0,6,7,0,10,10,0};
 for(int a=0;a<10;++a){
  float age=(f-marks[a])/24.f;if(age<0||age>1.236)continue;
  P e=ptr[attr[a]];if(e.p<=0)continue;
  C color=a<2?ice:a<7?jade:sun;
  for(int k=0;k<86;k++){
   float angle=rnd(1213*k+41*a)*6.283186f,s=rnd(239*k+927*a),speed=(.031+1.22*sq(s))*h;
   float mag=age*speed,x=e.x*w+mag*cosf(angle),y=e.y*h+mag*sinf(angle)+(.312*age*age-.086*age)*h;
   float fade=ga(age*2.196)*(.56+.44f*cosf(25*age+103*k));
   C c=k%5==0?sun:color;
   filament(b,w,h,x,y,angle,(1.98+.016*speed)*scale,(.54+1.051*s)*scale,c*(1.176*fade));
  }
 }
}
inline float tone(float x){
 x=max(0.f,x);return x<.719f?x:.719f+.281f*(1-expf(-3.56f*(x-.719f)));
}
extern "C" void frame(const U *rgba,U *rgb,int w,int h,int f,P *m){
 Sky sky(f);
 int n=w*h,bw=w/3+1,bh=h/3+1;
 Buf b(n),bg(bw*bh),mist(bw*bh);
 for(int j=0;j<bh;j++)for(int i=0;i<bw;i++){
  Air a=sky.skyAt(i*3.f/w,j*3.f/h);
  bg[j*bw+i]=a.sky;mist[j*bw+i]={a.fog,a.shaft,0};
 }
 float dawn=sky.dawn,cast=sky.aurora;
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
  int k=j*w+i;const auto *px=rgba+k*4;
  C target={px[0]/255.f,px[1]/255.f,px[2]/255.f};
  float opacity=px[3]/255.f;
  float u=(i+.5f)/w,v=(j+.5f)/h;
  C skyc=fetch(bg,bw,bh,i/3.f,j/3.f);
  C air=fetch(mist,bw,bh,i/3.f,j/3.f);
  float side=sm(.069,.414,abs(u-.5));
  float fog=air.r*(.217+.367*side);
  float y=.221*target.r+.709*target.g+.07*target.b;
  target=mix(C{.011,.032,.04},target,sm(-.14,.194,y)*.329+.683);
  target=target*mix({.992,1.014,1.038},{1.043,1.02,.969},dawn);
  target+=mix(ice,sun,dawn)*(.016*air.g+.013*side);
  C c=mix(skyc,target,opacity);
  c=mix(c,mix({.229,.348,.417},{.861,.676,.462},dawn),fog*opacity);
  c+=mix(ice,sun,dawn)*((.019+.013*side)*air.g);
  b[k]=c;
 }
 auto glow=[&](int id,C col,float p,float r,float streak){P q=m[id];if(q.p>0)shine(b,w,h,q.x,q.y,col,q.p*p,r,streak);};
 glow(0,jade,.864,39.2,1.327);glow(1,jade,.527,53,0);
 glow(2,mix(ice,jade,sm(126,148,f)),1.349,53,2.701);
 glow(3,f>=400?sun:jade,.689,21,1.527);
 for(int j:{4,5})glow(j,f>=352?sun:jade,f>=400?.33:.389,f>=216&&f<288?4.21:9.86,2.47);
 for(int j:{6,7})glow(j,jade,1.029,32,1.32);
 for(int j:{8,9})glow(j,jade,.668,17,2.73);
 for(int j:{11,12})glow(j,jade,.283,26,.64);
 glow(10,sun,.088,104,1.43);
 if(f>=336&&f<400){
  for(int j:{13,14})glow(j,f>=352?sun:jade,.975,26,1.436);
 }
 shower(b,w,h,sky,m);
 // Separable diffusion in multiple bands followed by an anamorphic horizontal pass.
 Buf bright(n),tmp(n);
 for(int k=0;k<n;k++){
  C c=b[k];float y=max({c.r,c.g,c.b});
  float a=sm(.484,1.06,y);
  bright[k]=c*c*((.912f-.612f*dawn)*a);
 }
 Buf beam=bright;
 for(int layer=0;layer<3;layer++){
  int r=(layer==0?2:layer==1?7:23)*h/408;
  soften(bright,tmp,w,h,r,r);soften(bright,tmp,w,h,r,r);
  for(int k=0;k<n;k++)b[k]+=bright[k]*(layer==0?.206:layer==1?.447:.379);
 }
 soften(beam,tmp,w,h,int(.067*w),1);soften(beam,tmp,w,h,int(.039*w),1);
 float fl=.391*ga((f-113)/2.36)+.134*ga((f-81)/2.1)+.159*ga((f-215)/2.641);
 float divinity=1.236*ga((f-352)/3.176)+.058*ga((f-399)/3.3);
 const float fade=sm(-2,14,f)*sm(479,463,f);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
  int k=j*w+i;
  float u=i*2.f/w-1,v=j*2.f/h-1,r=sq(u)+.619*sq(v);
  C c=b[k]+beam[k]*.316f;
  c=c*(1.103f-.044f*dawn-.218f*r-.028f*r*r);
  c+=ice*(fl*(.773+.219*u))+sun*(divinity*(1.268-.383*r));
  float l=(c.r*.238+c.g*.681+c.b*.081);
  c=mix({l,l,l},c,1.046f);
  float grain=(rnd(k+f*151637U)-.5f)*.0243f;
  C black={.005,.006,.008};
  c=c*C{1.029,1.056,1.061}-C{.033,.041,.039}+black;
  rgb[k*3]=U(255.f*fade*sat(tone(c.r)+grain));rgb[k*3+1]=U(255.f*fade*sat(tone(c.g)+grain));rgb[k*3+2]=U(255.f*fade*sat(tone(c.b)+grain));
 }
}

