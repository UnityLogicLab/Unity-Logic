#include <cassert>
#include <iostream>
#include <fstream>
using namespace std;
// s = 4*w + 2*u + v
int D(int s){return (s&3)^((s>>2)*3);}
int main(){
 long long hist[9]={}, exact=0, fixed=0, perm=0, reversible=0, both=0;
 ofstream out("continuations.csv");out<<"id,s0,s1,s2,s3,s4,s5,s6,s7,invertible\n";
 for(int bit=0;bit<3;bit++)for(int i=0;i<8;i++)assert(D(i)!=D(i^(1<<bit)));
 for(int id=0;id<(1<<24);id++){
  int f[8],p[8],seen[4]={},img=0;
  bool ok=true,stay=true;
  for(int i=0;i<8;i++){
   f[i]=(id>>(3*i))&7;p[i]=i;img|=1<<f[i];
   int a=D(i),b=D(f[i]);seen[a]|=1<<b;
   ok&=b==(a+1)%4;stay&=b==a;
  }
  int unionmask=0;bool bij=true;
  for(auto m:seen){bij&=(m&(m-1))==0;unionmask|=m;}
  bij&=unionmask==15;
  int loss=0;
  for(int t=1;t<=8;t++){
   int origin[8]={};
   for(int i=0;i<8;i++){
    p[i]=f[p[i]];
    if(origin[p[i]] && origin[p[i]]!=D(i)+1){loss=t;break;}
    origin[p[i]]=D(i)+1;
   }
   if(loss)break;
  }
  hist[loss]++;
  if(ok){out<<id;for(int j:f)out<<","<<j;out<<","<<(img==255)<<"\n";}
  assert(!ok||bij);assert(!bij||!loss);assert(img!=255||!loss);
  exact+=ok;fixed+=stay;perm+=bij;reversible+=img==255;both+=ok&&img==255;
 }
 for(int i=0;i<=8;i++)cout<<"loss "<<i<<" "<<hist[i]<<"\n";
 cout<<"exact "<<exact<<" frozen "<<fixed<<" phase_permutation "<<perm<<" reversible "<<reversible<<" exact_reversible "<<both<<"\n";
 assert(exact==256 && fixed==256 && perm==6144 && reversible==40320 && both==16);
}
