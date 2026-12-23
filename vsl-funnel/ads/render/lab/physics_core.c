/* One solver for everything that can be drawn: ropes, stacks, soft bodies, paper, liquid, and the outline of the man himself, all pushing each other.
   Particles + XPBD with small steps (Macklin 2019). Ropes are solved exactly, end to end, with a tridiagonal system, so a tug at one end really arrives at the other as a wave.
   Python owns the arrays and calls step() once per film frame, so anything can be changed between frames. x right, y depth, z up. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define V3(p,i) ((p)+3*(i))
static inline double dot(const double*a,const double*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
typedef struct {
  int n; double *x,*v,*w,*r; int *grp,*on,*lock; double *mu;             /* lock=1: stays at its own depth */
  int nd; int *di; double *dl,*dc,*dtear,*dyield; int *dalive;            /* links: pairs, rest, compliance, breaks at strain, bends for good at strain */
  int nr; int *rs,*ri; double *rl; double *rc;                            /* ropes: start of each chain, particle ids, rest length of every span, compliance per rope */
  int nc; int *cs,*ci; double *cr,*ck,*cq;                                /* clusters (shape matching): start, ids, rest offsets, stiffness, quaternion memory */
  int na; int *as,*ai; double *aA,*ac;                                    /* areas: loops of particles that keep their area (x,z): pressure */
  int nk; int *ki; double *k0,*k1;                                        /* driven particles: position at frame start / end */
  double g[3],drag,wind[3]; int nt; int *ti;                              /* air: triangles feel wind (paper glides instead of dropping) */
  int sw,sh; float *s0,*s1; double sx,sz,sc,sy0,sy1,svx,svz,smu,se;       /* the man: signed distance at frame start / end (units, + outside), its origin, cell, depth range, his speed, friction, bounce */
  int nb; double *b;                                                      /* fixed shapes, 12 numbers each: kind(0 capsule 1 box 2 plane 3 ring-inside), a xyz, b xyz, radius, friction, bounce, angle, group that ignores it */
  double maxv,sleep; int sub; double dt; double *load;                    /* load: contact push received by each particle this frame */
  int nf; int *fi; double fh,frho,fk,fvis,fcoh;                           /* liquid particles (x,z), kernel radius, rest density, relaxation, viscosity, cohesion */
} S;
static double sdf(const float*s,int W,int H,double u,double v,double*gx,double*gz){
  if(u<0)u=0; if(v<0)v=0; if(u>W-1.001)u=W-1.001; if(v>H-1.001)v=H-1.001; int i=(int)u,j=(int)v; double a=u-i,b=v-j; const float*p=s+j*W+i; double p00=p[0],p10=p[1],p01=p[W],p11=p[W+1];
  *gx=(p10-p00)*(1-b)+(p11-p01)*b; *gz=(p01-p00)*(1-a)+(p11-p10)*a; return (p00*(1-a)+p10*a)*(1-b)+(p01*(1-a)+p11*a)*b; }
static void push(double*x,const double*p,const double*n,double d,double mu,const double*sv,double h){ /* move out along n by d, then rub: the sideways slip since the last step is cut, at most mu*d (all of it when it can hold still) */
  double t[3]; for(int k=0;k<3;k++){x[k]+=n[k]*d; t[k]=x[k]-p[k]-sv[k]*h;} double q=dot(t,n),l=0; for(int k=0;k<3;k++){t[k]-=q*n[k]; l+=t[k]*t[k];} l=sqrt(l); if(l<1e-12)return; double s=l<mu*d*1.4?1:mu*d/l; if(s>1)s=1; for(int k=0;k<3;k++)x[k]-=t[k]*s; }
static void fluid(S*s,double*p,double h){
  int N=s->nf; double H=s->fh,H2=H*H; static int *hd=0,*nx=0,*nb=0,*nn=0; static int cap=0; enum{G=512,M=48};
  if(N>cap){cap=N+256; hd=realloc(hd,sizeof(int)*G*G); nx=realloc(nx,sizeof(int)*cap); nb=realloc(nb,sizeof(int)*cap*M); nn=realloc(nn,sizeof(int)*cap);}
  memset(hd,-1,sizeof(int)*G*G);
  #define CELL(a) (((int)floor((a)/H)%G+G)%G)
  for(int a=0;a<N;a++){int i=s->fi[a]; if(!s->on[i]){nx[a]=-2;continue;} int c=CELL(V3(p,i)[2])*G+CELL(V3(p,i)[0]); nx[a]=hd[c]; hd[c]=a;}
  for(int a=0;a<N;a++){nn[a]=0; int i=s->fi[a]; if(!s->on[i])continue; double X=V3(p,i)[0],Z=V3(p,i)[2]; int cx=CELL(X),cz=CELL(Z);
    for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++)for(int b=hd[((cz+dz+G)%G)*G+(cx+dx+G)%G];b>=0;b=nx[b])if(b!=a&&nn[a]<M){double u=X-V3(p,s->fi[b])[0],v=Z-V3(p,s->fi[b])[2]; if(u*u+v*v<H2)nb[a*M+nn[a]++]=b;}}
  static double *lam=0; static int cl=0; if(N>cl){cl=N+256; lam=realloc(lam,sizeof(double)*cl);} double k6=4/(M_PI*pow(H,8)),ks=-30/(M_PI*pow(H,5));
  for(int it=0;it<3;it++){
    for(int a=0;a<N;a++){int i=s->fi[a]; lam[a]=0; if(!s->on[i])continue; double rho=k6*H2*H2*H2,gx=0,gz=0,sg=0; for(int q=0;q<nn[a];q++){int j=s->fi[nb[a*M+q]]; double u=V3(p,i)[0]-V3(p,j)[0],v=V3(p,i)[2]-V3(p,j)[2],r2=u*u+v*v; if(r2>=H2)continue; double d=H2-r2; rho+=k6*d*d*d; double r=sqrt(r2)+1e-9,g=ks*(H-r)*(H-r)/r/s->frho; gx+=g*u; gz+=g*v; sg+=g*g*r2;}
      double C=rho/s->frho-1; if(C<0)C*=s->fcoh; lam[a]=-C/(sg+gx*gx+gz*gz+s->fk);}
    for(int a=0;a<N;a++){int i=s->fi[a]; if(!s->on[i]||s->w[i]==0)continue; double dx=0,dz=0; for(int q=0;q<nn[a];q++){int b=nb[a*M+q],j=s->fi[b]; double u=V3(p,i)[0]-V3(p,j)[0],v=V3(p,i)[2]-V3(p,j)[2],r2=u*u+v*v; if(r2>=H2)continue; double r=sqrt(r2)+1e-9,g=ks*(H-r)*(H-r)/r/s->frho,d=(H2-r2)/(H2*(1-.04)); double sc=-.0006*d*d*d*d; g*=lam[a]+lam[b]+sc; dx+=g*u; dz+=g*v;}
      double l=sqrt(dx*dx+dz*dz),m=.12*H; if(l>m){dx*=m/l;dz*=m/l;} V3(p,i)[0]+=dx; V3(p,i)[2]+=dz;}
  }
  for(int a=0;a<N;a++){int i=s->fi[a]; if(!s->on[i])continue; double vx=0,vz=0,W=0; for(int q=0;q<nn[a];q++){int j=s->fi[nb[a*M+q]]; double u=V3(p,i)[0]-V3(p,j)[0],v=V3(p,i)[2]-V3(p,j)[2],r2=u*u+v*v; if(r2>=H2)continue; double d=1-r2/H2; d*=d; W+=d; vx+=d*(V3(s->v,j)[0]-V3(s->v,i)[0]); vz+=d*(V3(s->v,j)[2]-V3(s->v,i)[2]);} if(W>0){V3(p,i)[0]+=s->fvis*vx/W*h; V3(p,i)[2]+=s->fvis*vz/W*h;}}
}
void step(S*s){
  int n=s->n; double h=s->dt/s->sub,*x=s->x,*v=s->v,*w=s->w; double*p=malloc(sizeof(double)*3*n),*q0=malloc(sizeof(double)*3*n); double rmax=0; for(int i=0;i<n;i++)if(s->on[i]&&s->r[i]>rmax)rmax=s->r[i]; memset(s->load,0,sizeof(double)*n);
  int mr=0; for(int a=0;a<s->nr;a++)if(s->rs[a+1]-s->rs[a]>mr)mr=s->rs[a+1]-s->rs[a]; double*A=malloc(sizeof(double)*(mr+2)*8);
  /* contact pairs: found once per quarter frame with a margin */
  int cap=1<<16,np=0,*pi=malloc(sizeof(int)*2*cap); enum{G=256}; int*hd=malloc(sizeof(int)*G*G),*nx=malloc(sizeof(int)*(n+1)); double cs=2*rmax+.12; char*isf=calloc(n,1); for(int a=0;a<s->nf;a++)isf[s->fi[a]]=1; int every=s->sub/6>0?s->sub/6:1;
  for(int it=0;it<s->sub;it++){
    double u1=(it+1.)/s->sub;
    if(it%every==0){ np=0; memset(hd,-1,sizeof(int)*G*G);
      #define CC(a) (((int)floor((a)/cs)%G+G)%G)
      for(int i=0;i<n;i++){if(!s->on[i]||s->r[i]<=0||isf[i])continue; int c=CC(V3(x,i)[2])*G+CC(V3(x,i)[0]); double*a=V3(x,i); int cx=CC(a[0]),cz=CC(a[2]);
        for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++)for(int j=hd[((cz+dz+G)%G)*G+(cx+dx+G)%G];j>=0;j=nx[j]){ if(s->grp[i]==s->grp[j]||(w[i]==0&&w[j]==0))continue; double*b=V3(x,j),d[3]={a[0]-b[0],a[1]-b[1],a[2]-b[2]},R=s->r[i]+s->r[j]+.10; if(dot(d,d)<R*R){ if(np>=cap){cap*=2;pi=realloc(pi,sizeof(int)*2*cap);} pi[2*np]=i;pi[2*np+1]=j;np++; } }
        nx[i]=hd[c]; hd[c]=i; } }
    /* predict */
    for(int i=0;i<n;i++){ double*a=V3(x,i),*b=V3(v,i),*c=V3(p,i); memcpy(V3(q0,i),a,24); if(!s->on[i]||w[i]==0){memcpy(c,a,24);continue;} double l=0; for(int k=0;k<3;k++){b[k]+=s->g[k]*h; b[k]*=1-s->drag*h; l+=b[k]*b[k];} l=sqrt(l); if(l>s->maxv)for(int k=0;k<3;k++)b[k]*=s->maxv/l; if(s->lock[i])b[1]=0; for(int k=0;k<3;k++)c[k]=a[k]+b[k]*h; }
    for(int t=0;t<s->nt;t++){ int*e=s->ti+3*t; if(!s->on[e[0]])continue; double*a=V3(p,e[0]),*b=V3(p,e[1]),*c=V3(p,e[2]),u[3],o[3],m[3],vv[3]; for(int k=0;k<3;k++){u[k]=b[k]-a[k];o[k]=c[k]-a[k];vv[k]=(V3(v,e[0])[k]+V3(v,e[1])[k]+V3(v,e[2])[k])/3-s->wind[k];} m[0]=u[1]*o[2]-u[2]*o[1];m[1]=u[2]*o[0]-u[0]*o[2];m[2]=u[0]*o[1]-u[1]*o[0]; double ar=sqrt(dot(m,m)); if(ar<1e-9)continue; double vn=dot(vv,m)/ar,f=-1.6*vn*fabs(vn)*ar*.5; double mx=.5*fabs(vn)/h; if(f>mx)f=mx; if(f<-mx)f=-mx; for(int z=0;z<3;z++)if(w[e[z]]>0)for(int k=0;k<3;k++)V3(p,e[z])[k]+=m[k]/ar*f*w[e[z]]*h*h/3; }
    for(int a=0;a<s->nk;a++){int i=s->ki[a]; for(int k=0;k<3;k++)V3(p,i)[k]=s->k0[3*a+k]*(1-u1)+s->k1[3*a+k]*u1;}
    /* links */
    for(int e=0;e<s->nd;e++){ if(!s->dalive[e])continue; int i=s->di[2*e],j=s->di[2*e+1]; if(!s->on[i]||!s->on[j])continue; double*a=V3(p,i),*b=V3(p,j),d[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]},l=sqrt(dot(d,d))+1e-12,W=w[i]+w[j]; if(W==0)continue; double C=l-s->dl[e]; if(s->dtear[e]>0&&C>s->dtear[e]*s->dl[e]){s->dalive[e]=0;continue;} double y=s->dyield[e]; if(y>0&&fabs(C)>y*s->dl[e]){s->dl[e]+=.25*(C-(C>0?1:-1)*y*s->dl[e]);} double m=C/(W+s->dc[e]/(h*h))/l; for(int k=0;k<3;k++){a[k]+=w[i]*m*d[k];b[k]-=w[j]*m*d[k];} }
    /* ropes, exact */
    for(int a=0;a<s->nr;a++){ int*id=s->ri+s->rs[a],m=s->rs[a+1]-s->rs[a]-1; if(m<1||!s->on[id[0]])continue; double*L=s->rl+s->rs[a],*N=A,*C=A+3*(mr+2),*B=C+(mr+2),*U=B+(mr+2),*Y=U+(mr+2); for(int rep=0;rep<2;rep++){
      for(int e=0;e<m;e++){double*P=V3(p,id[e]),*Q=V3(p,id[e+1]),d[3]={Q[0]-P[0],Q[1]-P[1],Q[2]-P[2]},l=sqrt(dot(d,d))+1e-12; for(int k=0;k<3;k++)N[3*e+k]=d[k]/l; C[e]=l-L[e]; B[e]=w[id[e]]+w[id[e+1]]+s->rc[a]/(h*h)+1e-9;}
      for(int e=0;e<m;e++){double lo=e?-w[id[e]]*dot(N+3*(e-1),N+3*e):0,up=e<m-1?-w[id[e+1]]*dot(N+3*e,N+3*(e+1)):0,dn=B[e]-(e?lo*U[e-1]:0); U[e]=up/dn; Y[e]=(C[e]-(e?lo*Y[e-1]:0))/dn;}
      for(int e=m-2;e>=0;e--)Y[e]-=U[e]*Y[e+1];
      for(int e=0;e<m;e++)for(int k=0;k<3;k++){V3(p,id[e])[k]+=w[id[e]]*Y[e]*N[3*e+k]; V3(p,id[e+1])[k]-=w[id[e+1]]*Y[e]*N[3*e+k];} } }
    /* pressure */
    for(int a=0;a<s->na;a++){ int*id=s->ai+s->as[a],m=s->as[a+1]-s->as[a]; if(!s->on[id[0]])continue; double ar=0,sg=0; for(int i=0;i<m;i++){double*P=V3(p,id[i]),*Q=V3(p,id[(i+1)%m]); ar+=.5*(P[0]*Q[2]-Q[0]*P[2]);} for(int i=0;i<m;i++){double*P=V3(p,id[(i+m-1)%m]),*Q=V3(p,id[(i+1)%m]),gx=.5*(Q[2]-P[2]),gz=.5*(P[0]-Q[0]); sg+=w[id[i]]*(gx*gx+gz*gz);} double la=-(ar-s->aA[a])/(sg+s->ac[a]/(h*h)+1e-12); double*T=malloc(sizeof(double)*2*m); for(int i=0;i<m;i++){double*P=V3(p,id[(i+m-1)%m]),*Q=V3(p,id[(i+1)%m]); T[2*i]=.5*(Q[2]-P[2])*la*w[id[i]]; T[2*i+1]=.5*(P[0]-Q[0])*la*w[id[i]];} for(int i=0;i<m;i++){V3(p,id[i])[0]+=T[2*i];V3(p,id[i])[2]+=T[2*i+1];} free(T); }
    if(s->nf)fluid(s,p,h);
    /* contacts between things */
    for(int e=0;e<np;e++){ int i=pi[2*e],j=pi[2*e+1]; double*a=V3(p,i),*b=V3(p,j),d[3]={a[0]-b[0],a[1]-b[1],a[2]-b[2]},R=s->r[i]+s->r[j],l2=dot(d,d); if(l2>=R*R||l2<1e-14)continue; double l=sqrt(l2),W=w[i]+w[j],C=R-l; if(C>.03)C=.03; for(int k=0;k<3;k++)d[k]/=l; double mi=w[i]/W,mj=w[j]/W; for(int k=0;k<3;k++){a[k]+=d[k]*C*mi;b[k]-=d[k]*C*mj;} s->load[i]+=C*mi; s->load[j]+=C*mj;
      double t[3],tl=0,mu=.5*(s->mu[i]+s->mu[j]); for(int k=0;k<3;k++)t[k]=(a[k]-V3(q0,i)[k])-(b[k]-V3(q0,j)[k]); double q=dot(t,d); for(int k=0;k<3;k++){t[k]-=q*d[k];tl+=t[k]*t[k];} tl=sqrt(tl); if(tl>1e-12){double f=tl<mu*C*1.4?1:mu*C/tl; if(f>1)f=1; for(int k=0;k<3;k++){a[k]-=t[k]*f*mi;b[k]+=t[k]*f*mj;}} }
    /* the man and the fixed shapes */
    double sv[3]={s->svx,0,s->svz},zero[3]={0,0,0};
    for(int i=0;i<n;i++){ if(!s->on[i]||w[i]==0||s->r[i]<=0)continue; double*a=V3(p,i),*o=V3(q0,i);
      if(s->s0&&a[1]>=s->sy0&&a[1]<=s->sy1){ double U=(a[0]-s->sx)/s->sc,Z=(s->sz-a[2])/s->sc,gx,gz,hx,hz; if(U>-4&&U<s->sw+4&&Z>-4&&Z<s->sh+30){ double d0=sdf(s->s0,s->sw,s->sh,U,Z,&gx,&gz),d1=sdf(s->s1,s->sw,s->sh,U,Z,&hx,&hz),d=d0*(1-u1)+d1*u1-s->r[i]; if(d<0){ double N[3]={gx*(1-u1)+hx*u1,0,-(gz*(1-u1)+hz*u1)},l=sqrt(dot(N,N)); if(l>1e-9){for(int k=0;k<3;k++)N[k]/=l; double dep=-d>.05?.05:-d; push(a,o,N,dep,s->smu,sv,h); s->load[i]+=dep; double vn=dot(V3(v,i),N); if(vn<-1.2&&s->se>0)for(int k=0;k<3;k++)a[k]-=s->se*vn*N[k]*h;} } } }
      for(int b=0;b<s->nb;b++){ double*c=s->b+12*b; if(c[11]>=0&&(int)c[11]==s->grp[i])continue; double N[3],d; int kd=(int)c[0];
        if(kd==0){ double u[3]={c[4]-c[1],c[5]-c[2],c[6]-c[3]},t[3]={a[0]-c[1],a[1]-c[2],a[2]-c[3]},uu=dot(u,u),k=uu>0?dot(t,u)/uu:0; k=k<0?0:k>1?1:k; for(int z=0;z<3;z++)N[z]=t[z]-u[z]*k; double l=sqrt(dot(N,N))+1e-12; for(int z=0;z<3;z++)N[z]/=l; d=l-c[7]-s->r[i]; }
        else if(kd==1){ double ca=cos(c[10]),sa=sin(c[10]),t[3]={a[0]-c[1],a[1]-c[2],a[2]-c[3]},q[3]={ca*t[0]+sa*t[2],t[1],-sa*t[0]+ca*t[2]},e[3]={fabs(q[0])-c[4],fabs(q[1])-c[5],fabs(q[2])-c[6]},m[3]={0,0,0}; if(e[0]<=0&&e[1]<=0&&e[2]<=0){int z=e[0]>e[1]?(e[0]>e[2]?0:2):(e[1]>e[2]?1:2); m[z]=q[z]>0?1:-1; d=e[z];} else {double l=0; for(int z=0;z<3;z++){m[z]=e[z]>0?e[z]*(q[z]>0?1:-1):0; l+=m[z]*m[z];} l=sqrt(l); for(int z=0;z<3;z++)m[z]/=l; d=l;} d-=s->r[i]+c[7]; N[0]=ca*m[0]-sa*m[2];N[1]=m[1];N[2]=sa*m[0]+ca*m[2]; }
        else if(kd==2){ N[0]=c[4];N[1]=c[5];N[2]=c[6]; d=(a[0]-c[1])*N[0]+(a[1]-c[2])*N[1]+(a[2]-c[3])*N[2]-s->r[i]; }
        else { N[0]=c[1]-a[0];N[1]=c[2]-a[1];N[2]=c[3]-a[2]; double l=sqrt(dot(N,N))+1e-12; for(int z=0;z<3;z++)N[z]/=l; d=c[7]-s->r[i]-l; }
        if(d<0){ double dep=-d>.08?.08:-d; push(a,o,N,dep,c[8],zero,h); s->load[i]+=dep; double vn=dot(V3(v,i),N); if(vn<-1.2&&c[9]>0)for(int k=0;k<3;k++)a[k]-=c[9]*vn*N[k]*h; } } }
    /* rigid and rubbery pieces: pull every cluster back to its own shape */
    for(int c=0;c<s->nc;c++){ int*id=s->ci+s->cs[c],m=s->cs[c+1]-s->cs[c]; if(!s->on[id[0]])continue; double*R0=s->cr+3*s->cs[c],cm[3]={0,0,0},M=0; for(int i=0;i<m;i++){double q=w[id[i]]>0?1/w[id[i]]:1e6; M+=q; for(int k=0;k<3;k++)cm[k]+=q*V3(p,id[i])[k];} for(int k=0;k<3;k++)cm[k]/=M;
      if(s->lock[id[0]]){ double sn=0,co=0; for(int i=0;i<m;i++){double*P=V3(p,id[i]),X=P[0]-cm[0],Z=P[2]-cm[2],q=w[id[i]]>0?1/w[id[i]]:1e6; co+=q*(R0[3*i]*X+R0[3*i+2]*Z); sn+=q*(R0[3*i]*Z-R0[3*i+2]*X);} double l=sqrt(sn*sn+co*co)+1e-12; sn/=l;co/=l; for(int i=0;i<m;i++)if(w[id[i]]>0){double*P=V3(p,id[i]); P[0]+=s->ck[c]*(cm[0]+co*R0[3*i]-sn*R0[3*i+2]-P[0]); P[2]+=s->ck[c]*(cm[2]+sn*R0[3*i]+co*R0[3*i+2]-P[2]);} }
      else { double F[3][3]={{0}},*q=s->cq+4*c; for(int i=0;i<m;i++){double*P=V3(p,id[i]); for(int a=0;a<3;a++)for(int b=0;b<3;b++)F[a][b]+=(P[a]-cm[a])*R0[3*i+b];}
        double Q[3][3]; for(int z=0;z<4;z++){ double a=q[0],b=q[1],e=q[2],d=q[3]; Q[0][0]=1-2*(e*e+d*d);Q[0][1]=2*(b*e-d*a);Q[0][2]=2*(b*d+e*a);Q[1][0]=2*(b*e+d*a);Q[1][1]=1-2*(b*b+d*d);Q[1][2]=2*(e*d-b*a);Q[2][0]=2*(b*d-e*a);Q[2][1]=2*(e*d+b*a);Q[2][2]=1-2*(b*b+e*e); double o[3]={0,0,0},t=0; for(int j=0;j<3;j++){o[0]+=Q[1][j]*F[2][j]-Q[2][j]*F[1][j];o[1]+=Q[2][j]*F[0][j]-Q[0][j]*F[2][j];o[2]+=Q[0][j]*F[1][j]-Q[1][j]*F[0][j]; for(int k=0;k<3;k++)t+=k==j?Q[0][j]*F[0][j]+Q[1][j]*F[1][j]+Q[2][j]*F[2][j]:0;} t=1/(fabs(t)+1e-9); double g=sqrt(dot(o,o))*t; if(g<1e-9)break; double sa=sin(g/2)/(g/t)*1.; double e0=cos(g/2),e1=o[0]*sa,e2=o[1]*sa,e3=o[2]*sa; double n0=e0*a-e1*b-e2*e-e3*d,n1=e0*b+e1*a+e2*d-e3*e,n2=e0*e-e1*d+e2*a+e3*b,n3=e0*d+e1*e-e2*b+e3*a,l=sqrt(n0*n0+n1*n1+n2*n2+n3*n3); q[0]=n0/l;q[1]=n1/l;q[2]=n2/l;q[3]=n3/l; }
        for(int i=0;i<m;i++)if(w[id[i]]>0){double*P=V3(p,id[i]),*R=R0+3*i; for(int k=0;k<3;k++)P[k]+=s->ck[c]*(cm[k]+Q[k][0]*R[0]+Q[k][1]*R[1]+Q[k][2]*R[2]-P[k]);} } }
    /* new speed */
    for(int i=0;i<n;i++){ if(!s->on[i])continue; double*a=V3(x,i),*b=V3(v,i),*c=V3(p,i); if(w[i]==0){for(int k=0;k<3;k++)b[k]=(c[k]-a[k])/h; memcpy(a,c,24); continue;} if(s->lock[i])c[1]=a[1]; double l=0; for(int k=0;k<3;k++){b[k]=(c[k]-a[k])/h;l+=b[k]*b[k];} if(s->load[i]>0&&l<s->sleep*s->sleep)for(int k=0;k<3;k++)b[k]*=.6; memcpy(a,c,24); }
  }
  free(p);free(q0);free(A);free(pi);free(hd);free(nx);free(isf);
}
