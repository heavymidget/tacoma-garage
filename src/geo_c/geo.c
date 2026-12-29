// small helpers: crease normals, vertex merge
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
// per corner normals: angle-weighted average over the faces round a vertex that lie within the crease angle of this face
void crease(int nv,int nf,const double*V,const int*F,double cosc,double*N){
  double*fn=malloc(sizeof(double)*3*nf),*w=malloc(sizeof(double)*3*nf);int*start=calloc(nv+2,sizeof(int)),*list=malloc(sizeof(int)*3*nf);
  for(int f=0;f<nf;f++){const double*a=V+3*F[3*f],*b=V+3*F[3*f+1],*c=V+3*F[3*f+2];double u[3],v[3],n[3];for(int k=0;k<3;k++){u[k]=b[k]-a[k];v[k]=c[k]-a[k];}
    n[0]=u[1]*v[2]-u[2]*v[1];n[1]=u[2]*v[0]-u[0]*v[2];n[2]=u[0]*v[1]-u[1]*v[0];double l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);if(l<1e-14)l=1e30;for(int k=0;k<3;k++)fn[3*f+k]=n[k]/l;
    for(int j=0;j<3;j++){const double*p=V+3*F[3*f+j],*q=V+3*F[3*f+(j+1)%3],*r=V+3*F[3*f+(j+2)%3];double s=0,A=0,B=0;for(int k=0;k<3;k++){double x=q[k]-p[k],y=r[k]-p[k];s+=x*y;A+=x*x;B+=y*y;}double d=sqrt(A*B);w[3*f+j]=d>1e-14?acos(fmax(-1,fmin(1,s/d))):0;start[F[3*f+j]+1]++;}}
  for(int i=0;i<nv;i++)start[i+1]+=start[i];int*at=malloc(sizeof(int)*(nv+1));memcpy(at,start,sizeof(int)*(nv+1));
  for(int f=0;f<nf;f++)for(int j=0;j<3;j++)list[at[F[3*f+j]]++]=3*f+j;
  for(int f=0;f<nf;f++)for(int j=0;j<3;j++){int v=F[3*f+j];double n[3]={0,0,0};const double*m=fn+3*f;for(int e=start[v];e<start[v+1];e++){int c=list[e],g=c/3;const double*q=fn+3*g;double d=m[0]*q[0]+m[1]*q[1]+m[2]*q[2];if(d>cosc||g==f){for(int k=0;k<3;k++)n[k]+=q[k]*w[c];}}
    double l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);if(l<1e-12){n[0]=m[0];n[1]=m[1];n[2]=m[2];l=1;}for(int k=0;k<3;k++)N[9*f+3*j+k]=n[k]/l;}
  free(fn);free(w);free(start);free(list);free(at);
}
