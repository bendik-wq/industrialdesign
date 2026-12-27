/* wheel_room: the drum as a thing in a dark room. One lamp, true shadows, a thin lens, an open shutter. How-to: wheel.md, driven by wheel_room.py
   Units: 1 = one panel along the turning. The axle lies on x, y is up, the lens looks along -z, the front panel stands at z = R0. All light is linear BGR. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#define NP 20
#define PI 3.14159265f
#define STEP (2*PI/NP)
#define SLOTS 21
typedef struct {float x,y,z;} V;
typedef struct {                        /* filled by wheel_room.py: only float, int and pointers in this order */
  float pos[3], ex[3], ey[3], ez[3];    /* lens: place, right, up, forward */
  float f, cx, cy, ap, fd;              /* focal length and middle in pixels, radius of the iris, distance in focus */
  float phi, k, phir, kr;               /* turning of panels and spokes, their open shutter; the same for the wooden rims (panels) */
  float lamp[3], aim[3], lpow, lsig, lrad, amb, wallg, bounce;
  float C, R0, bulge, gap, border;      /* paper: width, radius, how far it bulges, half the gap, white edge (share of the height) */
  float rimx, rimw, Ri, Ro, spx, spr, hubr, axr, axl, floor, wall;
  float lampon, dusk, sheen;
  float gain[SLOTS];                    /* light of its own for each panel */
  int W,H,spp,seed,j0,levels;           /* picture; most samples a pixel; strip number of slot 0 */
  int spp0; float tol;                  /* after spp0 samples a pixel is done if they differ by less than tol (display light, roughly) */
  int tw[4], th[4];
  const uint8_t *tex[SLOTS][4];         /* sRGB BGR */
  const uint8_t *wood; int ww,wh;       /* rim: along the turning (once round) x across, BGR */
  const uint8_t *wal; int pw,ph;        /* the panelled wall */
  const uint8_t *flo;                   /* the boards, same size */
  int y0,y1;
} P;
static float LUT[256]; static int ready=0;
static inline V v3(float x,float y,float z){V a={x,y,z};return a;}
static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v3(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));} static inline V cross(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x){return x<0?0:x>1?1:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline uint32_t hs(uint32_t a){a^=a>>16;a*=0x7feb352dU;a^=a>>15;a*=0x846ca68bU;a^=a>>16;return a;}
static inline float fr(float x){return x-floorf(x);}
enum {NONE,PAPER,BACK,RAIL,RIMO,RIMI,RIMS,SPOKE,HUB,AXLE,LEG,FLOOR,WALL,SHADE,GLOW};
static inline float at2(float y,float x){float a=fabsf(x),b=fabsf(y),q=(a<b?a:b)/((a<b?b:a)+1e-20f),s=q*q;float r=((((((((.0028662257f*s-.0161657367f)*s+.0429096138f)*s-.0752896400f)*s+.1065626393f)*s-.1420889944f)*s+.1999355085f)*s-.3333314528f)*s)*q+q;if(b>a)r=1.57079633f-r;if(x<0)r=PI-r;return y<0?-r:r;}      /* quick atan2, error under 1e-6 */
typedef struct {float t; int m; V n; float u,v; int j;} Hit;
static inline float panr(const P*p,float u){float w=1-4*u*u; return p->R0+p->bulge*w;}                     /* the paper between its two rails */
static inline int cyl(V o,V d,float r,float*a,float*b){float A=d.y*d.y+d.z*d.z,B=o.y*d.y+o.z*d.z,C=o.y*o.y+o.z*o.z-r*r,D=B*B-A*C;if(D<=0||A<1e-9f)return 0;D=sqrtf(D);*a=(-B-D)/A;*b=(-B+D)/A;return 1;}
static void paper(const P*p,V o,V d,float phi,Hit*h){
  float a,b; if(!cyl(o,d,p->R0+p->bulge+.002f,&a,&b))return; float hc=p->C*.5f;
  for(int s=0;s<2;s++){ float t=s?b:a; if(t<=1e-4f||t>=h->t+.1f)continue; float x=o.x+t*d.x; if(fabsf(x)>hc+.03f)continue; float q=0,u=0; int j=0,ok=1; float a2,b2;
    for(int i=0;i<3;i++){ float y=o.y+t*d.y,z=o.z+t*d.z; q=phi-at2(y,z)/STEP; j=(int)lrintf(q); u=q-j; if(!cyl(o,d,panr(p,u),&a2,&b2)){ok=0;break;} t=s?b2:a2; }
    if(!ok)continue; { float y=o.y+t*d.y,z=o.z+t*d.z; q=phi-at2(y,z)/STEP; u=q-lrintf(q); } int rail=fabsf(u)>.5f-p->gap; if(rail){ if(!cyl(o,d,p->R0-.035f,&a2,&b2))continue; t=s?b2:a2; }                /* through the gap the eye falls on the rail behind */
    if(t<=1e-4f||t>=h->t)continue; x=o.x+t*d.x; if(fabsf(x)>hc)continue; float y=o.y+t*d.y,z=o.z+t*d.z,r=sqrtf(y*y+z*z); q=phi-at2(y,z)/STEP; j=(int)lrintf(q); u=q-j; V n=v3(0,y/r,z/r);
    if(!rail){ float sl=-8*u*p->bulge; V tg=v3(0,-z/r,y/r); /* tg: way of growing u = down */ n=nrm(sub(n,mul(tg,sl/1.f))); }
    h->t=t; h->m=s?BACK:rail?RAIL:PAPER; h->n=s?mul(n,-1):n; h->u=x/p->C+.5f; h->v=(u+.5f-p->gap)/(1-2*p->gap); h->j=j; if(rail)h->v=fabsf(u)>.5f-p->gap?u:.5f-p->gap; if(!s)return; }
}
static void ring(const P*p,V o,V d,float side,float phir,Hit*h){                                              /* wooden rim: outside, inside, two flanks */
  float xc=side*p->rimx,x0=xc-p->rimw*.5f,x1=xc+p->rimw*.5f,a,b; const float bv=.016f;
  if(cyl(o,d,p->Ro,&a,&b)&&a>1e-4f&&a<h->t){float x=o.x+a*d.x;if(x>x0&&x<x1){float y=o.y+a*d.y,z=o.z+a*d.z;V n=v3(0,y/p->Ro,z/p->Ro);float e=fminf(x-x0,x1-x);if(e<bv){n.x+=(x<xc?-1:1)*(1-e/bv)*.9f;n=nrm(n);}h->t=a;h->m=RIMO;h->n=n;h->u=phir-at2(y,z)/STEP;h->v=(x-x0)/p->rimw;}}
  if(cyl(o,d,p->Ri,&a,&b)&&b>1e-4f&&b<h->t){float x=o.x+b*d.x;if(x>x0&&x<x1){float y=o.y+b*d.y,z=o.z+b*d.z;h->t=b;h->m=RIMI;h->n=v3(0,-y/p->Ri,-z/p->Ri);h->u=phir-at2(y,z)/STEP;h->v=(x-x0)/p->rimw;}}
  if(fabsf(d.x)>1e-6f){float x=d.x>0?x0:x1,t=(x-o.x)/d.x;if(t>1e-4f&&t<h->t){float y=o.y+t*d.y,z=o.z+t*d.z,r=sqrtf(y*y+z*z);if(r>p->Ri&&r<p->Ro){float e=fminf(p->Ro-r,r-p->Ri);V n=v3(d.x>0?-1:1,0,0);if(e<bv){float g=(p->Ro-r<r-p->Ri?1:-1)*(1-e/bv)*.9f;n=nrm(add(n,v3(0,g*y/r,g*z/r)));}h->t=t;h->m=RIMS;h->n=n;h->u=phir-at2(y,z)/STEP;h->v=(r-p->Ri)/(p->Ro-p->Ri);}}}
}
static inline float spk(const P*p,float r){float w=cl((r-p->hubr)/(p->Ri-p->hubr));float b=p->spr*(1.10f-.22f*w); b*=1+.42f*expf(-((w-.11f)*(w-.11f))/.00035f)+.30f*expf(-((w-.16f)*(w-.16f))/.0002f); return b;}     /* turned on a lathe */
static void spokes(const P*p,V o,V d,float side,float phi,Hit*h){
  float xs=side*p->spx,rb=p->spr*1.7f,ta,tb; if(fabsf(d.x)<1e-6f){if(fabsf(o.x-xs)>rb)return;ta=1e-4f;tb=h->t;}else{ta=(xs-rb-o.x)/d.x;tb=(xs+rb-o.x)/d.x;if(ta>tb){float q=ta;ta=tb;tb=q;}} float a,b;if(!cyl(o,d,p->Ri+.02f,&a,&b))return; ta=fmaxf(ta,fmaxf(a,1e-4f));tb=fminf(tb,fminf(b,h->t));if(ta>=tb)return;
  float A0=at2(o.y+ta*d.y,o.z+ta*d.z),A1=at2(o.y+tb*d.y,o.z+tb*d.z),dA=A1-A0;if(dA>PI)dA-=2*PI;if(dA<-PI)dA+=2*PI;float lo=fminf(A0,A0+dA),hi=fmaxf(A0,A0+dA);float rm=fminf(sqrtf((o.y+ta*d.y)*(o.y+ta*d.y)+(o.z+ta*d.z)*(o.z+ta*d.z)),sqrtf((o.y+tb*d.y)*(o.y+tb*d.y)+(o.z+tb*d.z)*(o.z+tb*d.z)));float w=asinf(cl(rb/fmaxf(rm,.05f)))+.05f;lo-=w;hi+=w;if(hi-lo>2*PI){lo=0;hi=2*PI-.001f;}
  float ph=(phi+.5f)*STEP; int i0=(int)ceilf((lo-ph)/STEP),i1=(int)floorf((hi-ph)/STEP);                         /* the spokes stand behind the gaps */
  for(int i=i0;i<=i1;i++){float an=ph+i*STEP;V e=v3(0,sinf(an),cosf(an)),c=sub(o,v3(xs,0,0));float de=dot(d,e),ce=dot(c,e);V dp=sub(d,mul(e,de)),cp=sub(c,mul(e,ce));float A=dot(dp,dp),B=dot(dp,cp),CC=dot(cp,cp);if(A<1e-8f)continue;float r=p->spr,t=-1,s=0;int ok=1;
    for(int q=0;q<4;q++){float D=B*B-A*(CC-r*r);if(D<=0){ if(q==0&&B*B-A*(CC-rb*rb)>0){r=rb;D=B*B-A*(CC-r*r);} else {ok=0;break;} }t=(-B-sqrtf(D))/A;s=ce+t*de;r=spk(p,s);}
    if(!ok||t<1e-4f||t>=h->t||s<p->hubr*.9f||s>p->Ri+.01f)continue;V pt=add(cp,mul(dp,t));h->t=t;h->m=SPOKE;h->n=nrm(pt);h->u=s;h->v=at2(pt.x,dot(pt,v3(0,-e.z,e.y)));h->j=i;}
}
static void tube(V o,V d,float x0,float x1,float r,int m,Hit*h){                                                /* a cylinder on the axle with its two ends */
  float a,b;if(cyl(o,d,r,&a,&b)&&a>1e-4f&&a<h->t){float x=o.x+a*d.x;if(x>x0&&x<x1){h->t=a;h->m=m;h->n=v3(0,(o.y+a*d.y)/r,(o.z+a*d.z)/r);h->u=x;h->v=1;}}
  if(fabsf(d.x)>1e-6f){float x=d.x>0?x0:x1,t=(x-o.x)/d.x;if(t>1e-4f&&t<h->t){float y=o.y+t*d.y,z=o.z+t*d.z,q=y*y+z*z;if(q<r*r){h->t=t;h->m=m;h->n=v3(d.x>0?-1:1,0,0);h->u=x;h->v=sqrtf(q)/r;}}}
}
static void box(V o,V d,V c,V ax,V ay,V az,V s,int m,Hit*h){
  V q=sub(o,c);float O[3]={dot(q,ax),dot(q,ay),dot(q,az)},D[3]={dot(d,ax),dot(d,ay),dot(d,az)},S[3]={s.x,s.y,s.z},t0=1e-4f,t1=h->t;int k=-1;float sg=1;
  for(int i=0;i<3;i++){if(fabsf(D[i])<1e-8f){if(fabsf(O[i])>S[i])return;continue;}float a=(-S[i]-O[i])/D[i],b=(S[i]-O[i])/D[i],g=-1;if(a>b){float z=a;a=b;b=z;g=1;}if(a>t0){t0=a;k=i;sg=g;}if(b<t1)t1=b;if(t0>=t1)return;}
  if(k<0)return;V n=mul(k==0?ax:k==1?ay:az,sg);h->t=t0;h->m=m;h->n=n;V r=add(o,mul(d,t0));h->u=dot(sub(r,c),ay);h->v=0;
}
static void wheel(const P*p,V o,V d,float phi,float phir,Hit*h){
  float a,b;if(cyl(o,d,p->Ro,&a,&b)&&b>0){float x0=p->rimx+p->rimw*.5f+.001f,ta=fmaxf(a,0),tb=fminf(b,h->t),xa=o.x+ta*d.x,xb=o.x+tb*d.x;if(!((xa>x0+.2f&&xb>x0+.2f)||(xa<-x0-.2f&&xb<-x0-.2f))){
    paper(p,o,d,phi,h);ring(p,o,d,-1,phir,h);ring(p,o,d,1,phir,h);spokes(p,o,d,-1,phi,h);spokes(p,o,d,1,phi,h);}}
  if(o.z>1.8f&&o.z+h->t*d.z>1.8f)return;                                                                          /* nothing of the stand is that far in front */
  tube(o,d,-p->spx-.13f,-p->spx+.13f,p->hubr,HUB,h);tube(o,d,p->spx-.13f,p->spx+.13f,p->hubr,HUB,h);tube(o,d,-p->axl,p->axl,p->axr,AXLE,h);tube(o,d,-p->spx-.19f,-p->spx+.19f,p->hubr*.62f,AXLE,h);tube(o,d,p->spx-.19f,p->spx+.19f,p->hubr*.62f,AXLE,h);
  for(int s=-1;s<=1;s+=2){float x=s*(p->axl-.13f);box(o,d,v3(x,0,0),v3(1,0,0),v3(0,1,0),v3(0,0,1),v3(.085f,.24f,.26f),LEG,h);for(int g=-1;g<=1;g+=2){V u=nrm(v3(0,p->floor,g*1.45f));float L=sqrtf(p->floor*p->floor+1.45f*1.45f);V w=cross(v3(1,0,0),u);V c=mul(u,L*.5f);c.x=x;box(o,d,c,v3(1,0,0),u,w,v3(.055f,L*.5f,.12f),LEG,h);}
    box(o,d,v3(x,p->floor+.05f,0),v3(1,0,0),v3(0,1,0),v3(0,0,1),v3(.09f,.05f,1.75f),LEG,h);}
}
static void lampthing(const P*p,V o,V d,Hit*h){                                                                 /* the shade: a cone, black outside, light inside */
  V L=v3(p->lamp[0],p->lamp[1],p->lamp[2]),a=nrm(sub(v3(p->aim[0],p->aim[1],p->aim[2]),L));V ap=sub(L,mul(a,.24f));float H=.50f,k=.30f/.50f,c2=1/(1+k*k);V q=sub(o,ap);float da=dot(d,a),qa=dot(q,a),A=da*da-c2,B=da*qa-dot(d,q)*c2,C=qa*qa-dot(q,q)*c2,D=B*B-A*C;
  if(D>0){D=sqrtf(D);float t0=(-B-D)/A,t1=(-B+D)/A;if(t0>t1){float z=t0;t0=t1;t1=z;}for(int i=0;i<2;i++){float t=i?t1:t0,s=qa+t*da;if(t>.01f&&t<h->t&&s>0&&s<H){V r=sub(add(q,mul(d,t)),mul(a,s));V n=nrm(sub(r,mul(a,k*k*s)));int in=dot(n,d)>0;h->t=t;h->m=in?GLOW:SHADE;h->n=in?mul(n,-1):n;h->u=s/H;break;}}}
  V c=add(ap,mul(a,.03f)),e=v3(0,1,0);V w=sub(o,c);V dp=v3(d.x,0,d.z),cp=v3(w.x,0,w.z);float AA=dot(dp,dp),BB=dot(dp,cp),r=.022f,DD=BB*BB-AA*(dot(cp,cp)-r*r);if(DD>0&&AA>1e-8f){float t=(-BB-sqrtf(DD))/AA;if(t>.01f&&t<h->t&&w.y+t*d.y>0){h->t=t;h->m=SHADE;h->n=nrm(add(cp,mul(dp,t)));h->u=.5f;}}(void)e;
}
static inline void tx(const uint8_t*t,int w,int h,float x,float y,int wrapx,float*o){                             /* bilinear, linear light */
  x-=.5f;y-=.5f;float fx=floorf(x),fy=floorf(y);int i=(int)fx,j=(int)fy;fx=x-fx;fy=y-fy;int i1=i+1,j1=j+1;if(wrapx){i=((i%w)+w)%w;i1=((i1%w)+w)%w;}else{i=i<0?0:i>=w?w-1:i;i1=i1<0?0:i1>=w?w-1:i1;}j=j<0?0:j>=h?h-1:j;j1=j1<0?0:j1>=h?h-1:j1;
  const uint8_t*a=t+3*(j*w+i),*b=t+3*(j*w+i1),*c=t+3*(j1*w+i),*d=t+3*(j1*w+i1);for(int k=0;k<3;k++)o[k]=(LUT[a[k]]*(1-fx)+LUT[b[k]]*fx)*(1-fy)+(LUT[c[k]]*(1-fx)+LUT[d[k]]*fx)*fy;
}
static float lit(const P*p,V x,V n,V L,float phi,float phir,V*ld,int shadow){                      /* shadow 2: only the rims can stand in the way */
                                      /* light of the lamp on a place: angle, distance, beam, shadow */
  V l=sub(L,x);float d2=dot(l,l),d=sqrtf(d2);l=mul(l,1/d);*ld=l;float c=dot(n,l);if(c<=0)return 0;V L0=v3(p->lamp[0],p->lamp[1],p->lamp[2]),a=nrm(sub(v3(p->aim[0],p->aim[1],p->aim[2]),L0));V dl=nrm(sub(x,L0));float ca=dot(a,dl);if(ca<.2f)return 0;float an=acosf(fminf(ca,1))/p->lsig;float s=expf(-an*an)+.035f*expf(-an*an*.18f);V t=sub(v3(p->aim[0],p->aim[1],p->aim[2]),L0);float e=p->lpow*c*s*dot(t,t)/d2;if(e<1e-5f)return 0;
  if(shadow){Hit h;h.t=d-.05f;h.m=NONE;V q=add(x,mul(n,.004f));if(shadow==2){ring(p,q,l,x.x<0?-1:1,phir,&h);if(h.m==NONE)ring(p,q,l,x.x<0?1:-1,phir,&h);}else wheel(p,q,l,phi,phir,&h);if(h.m!=NONE)return 0;}return e;
}
static inline float ggx(V n,V v,V l,float r){V h=nrm(add(v,l));float a=r*r,nh=fmaxf(dot(n,h),0),q=nh*nh*(a*a-1)+1,D=a*a/(PI*q*q);float vh=fmaxf(dot(v,h),0),F=powf(1-vh,5);return D*(.04f+.96f*F)*.25f;}
static void shade(const P*p,V o,V d,float phi,float phir,V L,float px,float r1,float r2,float*c,int depth){
  Hit h;h.t=1e9f;h.m=NONE;wheel(p,o,d,phi,phir,&h);if(!depth&&p->lampon>0)lampthing(p,o,d,&h);
  if(d.y<-1e-5f){float t=(p->floor-o.y)/d.y;if(t>1e-3f&&t<h.t){h.t=t;h.m=FLOOR;h.n=v3(0,1,0);}}
  if(d.z<-1e-5f){float t=(p->wall-o.z)/d.z;if(t>1e-3f&&t<h.t){h.t=t;h.m=WALL;h.n=v3(0,0,1);}}
  c[0]=c[1]=c[2]=0;if(h.m==NONE)return;V x=add(o,mul(d,h.t)),n=h.n,v=mul(d,-1);if(dot(n,v)<0&&h.m!=PAPER)n=mul(n,-1);float al[3],e,sp=0;V l;
  float up=.5f+.5f*n.y;                                                                                          /* breath of the room: a little from above, colder */
  const float A[3]={1.22f,1.04f,.92f};
  switch(h.m){
  case PAPER:{int s=h.j-p->j0;float g=1;if(s>=0&&s<SLOTS)g=p->gain[s];float bw=p->border,bh=p->border,asp=p->C/(1-2*p->gap);float ex=fminf(h.u,1-h.u)*asp,ey=fminf(h.v,1-h.v),ed=fminf(ex,ey);
      if(ed<bw||s<0||s>=SLOTS||!p->tex[s][p->levels-1]){al[0]=.50f;al[1]=.58f;al[2]=.62f;}
      else{float u=(h.u*asp-bw)/(asp-2*bw),w=(h.v-bh)/(1-2*bh);float tp=p->th[0]/(1-2*bh)/(1-2*p->gap)*h.t*px;int lv=0;while(lv<p->levels-1&&(tp>1.35f||!p->tex[s][lv])){tp*=.5f;lv++;}tx(p->tex[s][lv],p->tw[lv],p->th[lv],u*p->tw[lv],w*p->th[lv],0,al);}
      e=lit(p,x,n,L,phi,phir,&l,2);float ha=h.v*(1-2*p->gap),q=(1-h.v)*(1-2*p->gap),cc=1-.62f*expf(-ha/.022f)-.34f*expf(-ha/.085f)*1.f-.30f*expf(-q/.012f);float rx=(.5f-fabsf(h.u-.5f))*p->C;cc*=1-.35f*expf(-rx/.05f);                /* the rail above and the rims throw a soft shadow on the paper */
      if(e>0&&p->sheen>0)sp=p->sheen*ggx(n,v,l,.42f)*e;for(int k=0;k<3;k++)c[k]=(al[k]*(e+p->amb*(.4f+up)*A[k])*g+sp)*cc;return;}
  case BACK:al[0]=.10f;al[1]=.13f;al[2]=.16f;e=lit(p,x,n,L,phi,phir,&l,1);{float q=1-.6f*expf(-fmaxf(.5f-fabsf(h.v-.5f),0)/.04f);for(int k=0;k<3;k++)c[k]=al[k]*(e*.6f+p->amb*.45f*A[k])*q;}return;
  case RAIL:{float q=fabsf(fabsf(h.v)-.5f)/p->gap;V m=nrm(add(n,v3(0,0,0)));e=lit(p,x,m,L,phi,phir,&l,2);float b=(1-q*q)*.5f;for(int k=0;k<3;k++)c[k]=(.030f*(e+p->amb)+ (e>0?ggx(m,v,l,.36f)*.5f*e:0))*b*A[k];return;}
  case RIMO:case RIMI:case RIMS:{float a=fr(h.u/NP)*p->ww,b;if(h.m==RIMO)b=.02f+.40f*h.v;else if(h.m==RIMS)b=.48f+.50f*h.v;else b=.2f;tx(p->wood,p->ww,p->wh,a,b*p->wh,1,al);int st=0;float ru=h.u-floorf(h.u);
      if(h.m==RIMS){const float bd[5]={.10f,.155f,.42f,.47f,.76f};for(int i=0;i<5;i++){float w=(h.v-bd[i])/.016f;if(fabsf(w)<3){float g=expf(-w*w);for(int k=0;k<3;k++)al[k]*=1-.62f*g;float t=w*expf(-w*w*.5f)*.55f;float yy=x.y/(sqrtf(x.y*x.y+x.z*x.z)),zz=x.z/(sqrtf(x.y*x.y+x.z*x.z));n=nrm(add(n,v3(0,t*yy,t*zz)));}}}
      if(h.m==RIMO){const float bd[2]={.17f,.83f};for(int i=0;i<2;i++){float w=(h.v-bd[i])/.022f;if(fabsf(w)<3){float g=expf(-w*w);for(int k=0;k<3;k++)al[k]*=1-.55f*g;n=nrm(add(n,v3(w*expf(-w*w*.5f)*.5f,0,0)));}}}
      if(h.m==RIMO){float q=fabsf(h.v-.5f);st=q<.13f;if(!st&&q<.15f)for(int k=0;k<3;k++)al[k]*=.25f;}
      if(h.m==RIMS){st=h.v>.84f;if(!st&&h.v>.815f)for(int k=0;k<3;k++)al[k]*=.25f;}
      if(st){float ry=h.m==RIMO?(h.v-.5f)*p->rimw:(h.v-.92f)*(p->Ro-p->Ri),rx=(ru-.5f),rr=sqrtf(rx*rx+ry*ry)*1.5f;float g=(al[1]-.03f)*.5f;al[0]=.017f+g*.20f;al[1]=.017f+g*.19f;al[2]=.018f+g*.18f;if(rr<.020f){V tg=nrm(cross(n,v3(1,0,0)));n=nrm(add(n,add(mul(v3(1,0,0),ry*26),mul(tg,rx*26))));al[0]=al[1]=al[2]=.05f;}else if(rr<.028f)al[0]=al[1]=al[2]=.008f;}
      e=lit(p,x,n,L,phi,phir,&l,1);if(e>0)sp=ggx(n,v,l,st?.34f:.33f)*e*(st?2.6f:1.5f);float bo=h.m==RIMS&&fabsf(x.x)<p->rimx?p->bounce:0;for(int k=0;k<3;k++)c[k]=al[k]*(e+p->amb*(.4f+up)*A[k]+bo)+sp*(st?1.f:.9f);return;}
  case SPOKE:{float a=fr(h.j*.13f+h.v*.03f),s=h.u*.21f;tx(p->wood,p->ww,p->wh,(a+s*.35f)*p->ww*.25f,(.05f+.35f*fr(h.v/6.2832f+.5f))*p->wh,1,al);e=lit(p,x,n,L,phi,phir,&l,1);if(e>0)sp=ggx(n,v,l,.31f)*e*1.7f;float q=ss(p->hubr*.8f,p->hubr+.35f,h.u);for(int k=0;k<3;k++)c[k]=al[k]*(e+p->amb*(.4f+up)*A[k]*(.55f+.45f*q))+sp;return;}
  case HUB:case AXLE:case LEG:{float b=h.m==HUB?.022f:h.m==AXLE?.040f:.013f;if(h.m==HUB&&fabsf(n.x)>.5f){float q=h.v;b*=q>.93f?.4f:q>.66f&&q<.69f?.3f:1;}e=lit(p,x,n,L,phi,phir,&l,1);if(e>0)sp=ggx(n,v,l,h.m==AXLE?.26f:.36f)*e*(h.m==LEG?1.2f:4.f);float F=powf(1-fmaxf(dot(n,v),0),4);{V rr=sub(mul(n,2*dot(n,v)),v);float w=ss(-.2f,.9f,rr.y*.6f+rr.z*.5f);b*=.45f+1.5f*w*w;}for(int k=0;k<3;k++)c[k]=b*(e+p->amb*(.4f+up)*A[k])+sp+p->amb*F*.10f*A[k];return;}
  case SHADE:{float F=powf(1-fmaxf(dot(n,v),0),3);for(int k=0;k<3;k++)c[k]=(.02f+.30f*F)*(p->amb*2)*A[k]+.0010f+(h.u>.95f?.035f*(1.1f-.3f*k):0);return;}
  case GLOW:{const float G[3]={.62f,.86f,1.f};float q=.25f+.75f*(1-h.u);for(int k=0;k<3;k++)c[k]=p->lampon*G[k]*q;return;}
  case WALL:{float s=.21f;tx(p->wal,p->pw,p->ph,(x.x*s+.5f)*p->ph,(.62f-x.y*s)*p->ph,1,al);float r=((x.x+1.2f)*(x.x+1.2f))/26.f+((x.y+.2f)*(x.y+.2f))/9.f;float g=p->wallg*expf(-r);for(int k=0;k<3;k++)c[k]=al[k]*(g+p->amb*.35f*A[k]);return;}
  case FLOOR:{tx(p->flo,p->pw,p->ph,(x.z*.21f+.5f)*p->ph,(.5f+.105f*x.x)*p->ph,1,al);e=lit(p,x,n,L,phi,phir,&l,1);float r=((x.x)*(x.x))/9.f+((x.z-1.f)*(x.z-1.f))/12.f;float ao=1-.75f*expf(-r*.8f);for(int k=0;k<3;k++)c[k]=al[k]*(e*.8f+p->amb*ao*A[k]);
      if(!depth){V rd=v3(d.x+(r1-.5f)*.10f,-d.y+(r2-.5f)*.05f,d.z);rd=nrm(rd);float q[3];shade(p,add(x,v3(0,.003f,0)),rd,phi,phir,L,px,r1,r2,q,1);float F=.05f+.95f*powf(1-fmaxf(-d.y,0),5);F=fminf(F,.42f);for(int k=0;k<3;k++)c[k]+=q[k]*F;}return;}
  }
}
void render(const P*p,float*out){
  if(!ready){for(int i=0;i<256;i++){float x=i/255.f;LUT[i]=x<=.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}ready=1;}
  V O=v3(p->pos[0],p->pos[1],p->pos[2]),X=v3(p->ex[0],p->ex[1],p->ex[2]),Y=v3(p->ey[0],p->ey[1],p->ey[2]),Z=v3(p->ez[0],p->ez[1],p->ez[2]);V L0=v3(p->lamp[0],p->lamp[1],p->lamp[2]),la=nrm(sub(v3(p->aim[0],p->aim[1],p->aim[2]),L0)),lx=nrm(cross(la,v3(1,0,.01f))),ly=cross(la,lx);
  static const float R[7]={.754877666f,.569840291f,.6710436067f,.8191725134f,.618033989f,.5497004779f,.4502995221f};
  for(int y=p->y0;y<p->y1;y++)for(int x=0;x<p->W;x++){float acc[3]={0,0,0};uint32_t s=hs(x*1973u+y*9277u+(uint32_t)p->seed*26699u);float u0[7];for(int i=0;i<7;i++){s=hs(s+0x9e3779b9u);u0[i]=(s>>8)*(1.f/16777216.f);}
    float mn=9,mx=-9;int done=0;for(int i=0;i<p->spp;i++){if(i==p->spp0&&mx-mn<p->tol)break;float r[7];for(int k=0;k<7;k++)r[k]=fr(u0[k]+i*R[k]);
      float gx=x+.5f+(r[0]+0*r[1]-.5f)*1.15f,gy=y+.5f+(r[1]-.5f)*1.15f;V d=add(Z,add(mul(X,(gx-p->cx)/p->f),mul(Y,-(gy-p->cy)/p->f)));V o=O;
      if(p->ap>0){float a=2*PI*r[2],q=p->ap*sqrtf(r[3]);V fp=add(O,mul(d,p->fd));o=add(O,add(mul(X,q*cosf(a)),mul(Y,q*sinf(a))));d=sub(fp,o);}d=nrm(d);
      float t=r[4]-.5f;float phi=p->phi+t*p->k,phir=p->phir+t*p->kr;float a=2*PI*r[5],q=p->lrad*sqrtf(r[6]);V L=add(L0,add(mul(lx,q*cosf(a)),mul(ly,q*sinf(a))));float c[3];shade(p,o,d,phi,phir,L,1.f/p->f,r[3],r[2],c,0);
      for(int k=0;k<3;k++)acc[k]+=fminf(c[k],3.f);float y_=sqrtf(fmaxf(c[1],0));if(y_<mn)mn=y_;if(y_>mx)mx=y_;done++;}
    float*w=out+3*((y-p->y0)*p->W+x);for(int k=0;k<3;k++)w[k]=acc[k]/done;}
}
