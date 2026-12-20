#include <array>
#include <random>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <cmath>
using namespace std;
const int N=32;
using A=array<double,N>;
ofstream out("runs.csv"),tr("series.csv");
void run(int type,int h,int start,double c,int seed,int step,int T){
 mt19937 gen(seed); auto rnd=[&](){return gen()/4294967296.;};
 A x,w,u,v,g,a,b;
 for(int i=0;i<N;i++) g[i]=20*(1+h*.01*(2*rnd()-1));
 for(int i=0;i<N;i++){x[i]=.05+.9*rnd();w[i]=.05+.9*rnd();if(start==0)x[i]=w[i]=.5;}
 auto rhs=[&](const A& X,const A& W){
 double avg=0;A z;double group[4]={};
 for(int i=0;i<N;i++){z[i]=X[i]*W[i];avg+=z[i]/N;group[i/8]+=z[i]/8;}
 for(int i=0;i<N;i++){
 double m=z[i]+c*((type?.8*group[i/8]+.2*avg:avg)-z[i]);
 a[i]=(1-X[i])*(.04+g[i]*m*m)-X[i];b[i]=.02*(1-W[i]-4*X[i]*W[i]);
 }};
 double dt=1./step;int count=0,mix=0,low[3]={},up[N]={};double floorX=1,spread=0;
 for(int j=0;j<T*step;j++){
 rhs(x,w);
 if(j>=T*step/2){
 double mx=*max_element(x.begin(),x.end()),mn=*min_element(x.begin(),x.end());
 count++;floorX=min(floorX,mx);spread+=mx-mn;low[0]+=mx<.2;low[1]+=mx<.35;low[2]+=mx<.5;
 mix+=(*max_element(a.begin(),a.end())>.005 && *min_element(a.begin(),a.end())<-.005);
 if(seed==0 && start==0 && step==20 && T==2400 && j>=(T-180)*step && j%(step/4)==0 && c==.05){
 tr<<type<<','<<h<<','<<j*dt;for(double q:x)tr<<','<<q;tr<<'\n';}
 }
 for(int i=0;i<N;i++){u[i]=x[i]+.5*dt*a[i];v[i]=w[i]+.5*dt*b[i];}
 rhs(u,v);
 for(int i=0;i<N;i++){double old=x[i];x[i]+=dt*a[i];w[i]+=dt*b[i];if(j>=T*step/2 && old<.5 && x[i]>=.5)up[i]++;}
 }
 out<<type<<','<<h<<','<<start<<','<<c<<','<<seed<<','<<dt<<','<<T<<','<<floorX<<','<<spread/count<<','<<(double)mix/count;
 for(int q:low)out<<','<<(double)q/count;out<<','<<*min_element(up,up+N)<<','<<*max_element(up,up+N)<<'\n';
}
int main(){
out<<"blocks,heterogeneity,random_start,coupling,seed,dt,T,minmax,range,opposite,low20,low35,low50,minup,maxup\n";
tr<<"blocks,h,t";for(int i=0;i<N;i++)tr<<",x"<<i;tr<<"\n";
for(int t:{0,1})for(int h:{0,10})for(int r:{0,1})for(double c:{0.,.01,.05,.2,.5})for(int s=0;s<12;s++)run(t,h,r,c,s,20,2400);
for(int t:{0,1})for(int s=0;s<12;s++)for(double c:{.01,.05,.2}){
run(t,10,0,c,s,40,2400);run(t,10,0,c,s,20,12000);}
}
