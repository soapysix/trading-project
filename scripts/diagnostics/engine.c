/* Fast simulator for diagnostics. Same rules as vestbot/backtest.py (scripts/diagnostics/verify.py asserts it). */
#include <math.h>
#include <stdlib.h>
#define NRR 19
typedef struct { double comm, spread_half, slip, fund; } Cost;      /* fractions of price; fund per bar */

/* One configuration. Per-trade output, 12 doubles: signal, net R, price pnl, spread, slippage, commission, funding (all / risk unit),
   gross R (price-only stop), gross pnl in ATR, risk unit in bps, bars held, reason (0 stop, 1 target, 2 time/end, 3 stop bar that also reached target) */
int sim(int n, const double*o,const double*h,const double*l,const double*c,const double*atr,int m,const int*bar,const int*sg,const double*stop0,
        double rr,int start,int end,const double*k,int delay,double be,double trail,int maxbars,int onepos,double*out){
  Cost C={k[0],k[1],k[2],k[3]}; int cnt=0,free_at=-1;
  for(int x=0;x<m;x++){
    int i=bar[x]+1+delay; double s=sg[x];
    if(bar[x]<start||(onepos&&bar[x]<free_at)) continue;
    if(i>=end) break;
    double half=(C.spread_half+C.slip)*fabs(o[i]), fill=o[i]+s*half, stop=stop0[x], dist=s*(fill-stop), raw=s*(o[i]-stop);
    if(dist<=0) continue;
    double tgt=fill+s*rr*dist, U=dist+2*C.comm*fabs(fill)+half, px=0; int j,reason=-1; double st=stop;
    int lim=(maxbars>0&&i+maxbars<end)?i+maxbars:end;
    for(j=i;j<lim;j++){
      double hi=s>0?h[j]:-l[j], lo=s>0?l[j]:-h[j];
      if(lo<=s*st){ px=(s*o[j]<s*st)?o[j]:st; reason=(hi>=s*tgt)?3:0; break; }
      if(hi>=s*tgt){ px=tgt; reason=1; break; }
      if(be>0&&hi>=s*(fill+s*be*dist)&&s*fill>s*st) st=fill;
      if(trail>0){ double t=s*c[j]-trail*atr[j]; if(t>s*st) st=s*t; }
    }
    if(reason<0){ j=lim-1; px=c[j]; reason=2; }
    double*r=out+12*cnt++; int held=j-i+1;
    r[0]=x; r[2]=s*(px-o[i])/U; r[3]=C.spread_half*(fabs(o[i])+fabs(px))/U; r[4]=C.slip*(fabs(o[i])+fabs(px))/U;
    r[5]=C.comm*(fabs(fill)+fabs(px))/U; r[6]=C.fund*fabs(fill)*held/U; r[1]=r[2]-r[3]-r[4]-r[5]-r[6];
    r[7]=raw>0?s*(px-o[i])/raw:0; r[8]=s*(px-o[i])/atr[bar[x]]; r[9]=U/fabs(o[i])*1e4; r[10]=held; r[11]=reason; free_at=j;
  }
  return cnt;
}

/* Whole published protocol for one test. out: for each rr: n,mean of train/val/oos (6 x 19), then rr index, oos sd, wf n, wf mean, wf windows>0, wf windows */
static void walk(int n,const double*c,int m,const int*bar,const int*sg,const int*ok,const double*fill,const double*U,const int*ex,const double*R,
                 const double*k,int q,int a,int b,double*N,double*S,double*SS){
  double cnt=0,sum=0,ss=0; int fr=-1;
  int lo=0,hi=m; while(lo<hi){int mid=(lo+hi)/2; if(bar[mid]<a) lo=mid+1; else hi=mid;}
  for(int x=lo;x<m;x++){
    int i=bar[x]+1; if(bar[x]<fr) continue; if(i>=b) break; if(!ok[x]) continue;
    int j=ex[x*NRR+q]; double r;
    if(j>=b){ j=b-1; double px=c[j],s=sg[x]; r=(s*(px-s*(k[1]+k[2])*fabs(px)-fill[x])-k[0]*(fabs(fill[x])+fabs(px))-k[3]*fabs(fill[x])*(j-i+1))/U[x]; }
    else r=R[x*NRR+q];
    cnt++; sum+=r; ss+=r*r; fr=j;
  }
  *N=cnt; *S=cnt?sum/cnt:NAN; *SS=ss;
}
void pipeline(int n,const double*o,const double*h,const double*l,const double*c,int m,const int*bar,const int*sg,const double*stop,
              const double*k,int minsample,double*out){
  int*ex=malloc(sizeof(int)*m*NRR+8),*ok=malloc(sizeof(int)*m+8); double*R=malloc(sizeof(double)*m*NRR+8),*F=malloc(sizeof(double)*m+8),*U=malloc(sizeof(double)*m+8);
  for(int x=0;x<m;x++){
    int i=bar[x]+1; double s=sg[x]; ok[x]=0; if(i>=n) continue;
    double half=(k[1]+k[2])*fabs(o[i]); F[x]=o[i]+s*half; double dist=s*(F[x]-stop[x]); if(dist<=0) continue; ok[x]=1;
    U[x]=dist+2*k[0]*fabs(F[x])+half; int q=0;
    for(int j=i;j<n&&q<NRR;j++){
      double hi=s>0?h[j]:-l[j], lo=s>0?l[j]:-h[j]; int st=lo<=s*stop[x];
      for(;q<NRR;q++){
        double px;
        if(st) px=(s*o[j]<s*stop[x])?o[j]:stop[x];
        else { double t=F[x]+s*(0.5+0.25*q)*dist; if(hi<s*t) break; px=t; }
        ex[x*NRR+q]=j; R[x*NRR+q]=(s*(px-s*(k[1]+k[2])*fabs(px)-F[x])-k[0]*(fabs(F[x])+fabs(px))-k[3]*fabs(F[x])*(j-i+1))/U[x];
      }
    }
    for(;q<NRR;q++) ex[x*NRR+q]=n;
  }
  int a=(int)(n*0.6),b=(int)(n*0.8),e[4]={0,a,b,n}; double SS,sdss=0;
  for(int s=0;s<3;s++) for(int q=0;q<NRR;q++) walk(n,c,m,bar,sg,ok,F,U,ex,R,k,q,e[s],e[s+1],&out[(s*2)*NRR+q],&out[(s*2+1)*NRR+q],&SS);
  double*t=out+6*NRR; int best=-1; for(int q=0;q<NRR;q++) if(out[q]>=minsample&&(best<0||out[NRR+q]>out[NRR+best])) best=q;
  t[0]=best; t[1]=t[3]=NAN; t[2]=t[4]=t[5]=0;
  if(best>=0){
    double N,M; walk(n,c,m,bar,sg,ok,F,U,ex,R,k,best,b,n,&N,&M,&sdss); t[1]=N>1?sqrt(fmax(sdss-N*M*M,0)/(N-1)):NAN;
    int tr=(int)(n*0.4),te=(int)(n*0.1); double wn=0,ws=0;
    for(int s=0;s+tr+te<=n;s+=te){
      int bq=-1; double bm=0; for(int q=0;q<NRR;q++){ walk(n,c,m,bar,sg,ok,F,U,ex,R,k,q,s,s+tr,&N,&M,&SS); if(N>=30&&(bq<0||M>bm)){bq=q;bm=M;} }
      t[5]++; if(bq<0) continue;
      walk(n,c,m,bar,sg,ok,F,U,ex,R,k,bq,s+tr,s+tr+te,&N,&M,&SS); if(N>0){ wn+=N; ws+=N*M; if(M>0) t[4]++; }
    }
    t[2]=wn; t[3]=wn?ws/wn:NAN;
  }
  free(ex);free(ok);free(R);free(F);free(U);
}
