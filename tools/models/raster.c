#include <math.h>
/* S: n x 3 kose x,y,q (q buyuk = yakin). Alfa maskeli ucgenler icin mask/ofs. */
void raster(int n,const double*S,const double*uv,const int*mask_id,const unsigned char**masks,const int*mw,const int*mh,
            int W,int H,float*zb,int*tid,float*bw){
  for(int i=0;i<n;i++){
    const double*p=S+9*i;
    double x0=fmin(p[0],fmin(p[3],p[6])),x1=fmax(p[0],fmax(p[3],p[6]));
    double y0=fmin(p[1],fmin(p[4],p[7])),y1=fmax(p[1],fmax(p[4],p[7]));
    if(x1<0||y1<0||x0>=W||y0>=H) continue;
    int ix0=x0<0?0:(int)x0, ix1=x1>W-1?W-1:(int)ceil(x1), iy0=y0<0?0:(int)y0, iy1=y1>H-1?H-1:(int)ceil(y1);
    if(ix1>W-1)ix1=W-1; if(iy1>H-1)iy1=H-1;
    double d=(p[4]-p[7])*(p[0]-p[6])+(p[6]-p[3])*(p[1]-p[7]);
    if(fabs(d)<1e-9) continue;
    int m=mask_id[i];
    for(int y=iy0;y<=iy1;y++){
      double py=y+.5;
      for(int x=ix0;x<=ix1;x++){
        double px=x+.5;
        double a=((p[4]-p[7])*(px-p[6])+(p[6]-p[3])*(py-p[7]))/d;
        double b=((p[7]-p[1])*(px-p[6])+(p[0]-p[6])*(py-p[7]))/d;
        double c=1-a-b;
        if(a<-1e-6||b<-1e-6||c<-1e-6) continue;
        double q=a*p[2]+b*p[5]+c*p[8];
        long k=(long)y*W+x;
        if((float)q<=zb[k]) continue;
        double A=a*p[2]/q,B=b*p[5]/q,C=c*p[8]/q; /* perspektif dogru */
        if(m>=0){
          const double*t=uv+6*i;
          double u=A*t[0]+B*t[2]+C*t[4],v=A*t[1]+B*t[3]+C*t[5];
          u-=floor(u); v-=floor(v);
          int tx=(int)(u*mw[m])%mw[m], ty=(int)((1-v)*mh[m])%mh[m];
          if(masks[m][ty*mw[m]+tx]<110) continue;
        }
        zb[k]=(float)q; tid[k]=i;
        if(bw){bw[2*k]=(float)A; bw[2*k+1]=(float)B;}
      }
    }
  }
}
