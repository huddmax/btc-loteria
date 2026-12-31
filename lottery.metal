#include <metal_stdlib>
using namespace metal;
constant uint K[]={0x428a2f98u,0x71374491u,0xb5c0fbcfu,0xe9b5dba5u,0x3956c25bu,0x59f111f1u,0x923f82a4u,0xab1c5ed5u,0xd807aa98u,0x12835b01u,0x243185beu,0x550c7dc3u,0x72be5d74u,0x80deb1feu,0x9bdc06a7u,0xc19bf174u,0xe49b69c1u,0xefbe4786u,0xfc19dc6u,0x240ca1ccu,0x2de92c6fu,0x4a7484aau,0x5cb0a9dcu,0x76f988dau,0x983e5152u,0xa831c66du,0xb00327c8u,0xbf597fc7u,0xc6e00bf3u,0xd5a79147u,0x6ca6351u,0x14292967u,0x27b70a85u,0x2e1b2138u,0x4d2c6dfcu,0x53380d13u,0x650a7354u,0x766a0abbu,0x81c2c92eu,0x92722c85u,0xa2bfe8a1u,0xa81a664bu,0xc24b8b70u,0xc76c51a3u,0xd192e819u,0xd6990624u,0xf40e3585u,0x106aa070u,0x19a4c116u,0x1e376c08u,0x2748774cu,0x34b0bcb5u,0x391c0cb3u,0x4ed8aa4au,0x5b9cca4fu,0x682e6ff3u,0x748f82eeu,0x78a5636fu,0x84c87814u,0x8cc70208u,0x90befffau,0xa4506cebu,0xbef9a3f7u,0xc67178f2u};
constant uint IV[]={0x6a09e667u,0xbb67ae85u,0x3c6ef372u,0xa54ff53au,0x510e527fu,0x9b05688cu,0x1f83d9abu,0x5be0cd19u};
uint bs(uint x){return rotate(x&0xff00ffu,24u)|rotate(x&0xff00ff00u,8u);}
#define R(x,n) rotate(x,uint(32-n))
inline void block(thread uint *s,thread uint *w){
 uint a=s[0],b=s[1],c=s[2],d=s[3],e=s[4],f=s[5],g=s[6],h=s[7];
 #pragma unroll
 for(int i=0;i<64;i++){
 uint x=w[(i+1)%16],y=w[(i+14)%16];
 if(i>=16)w[i%16]+=(R(x,7)^R(x,18)^(x>>3))+w[(i+9)%16]+(R(y,17)^R(y,19)^(y>>10));
 uint t=h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+w[i%16];
 uint u=(R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c));
 h=g;g=f;f=e;e=d+t;d=c;c=b;b=a;a=t+u;
 }
 s[0]+=a;s[1]+=b;s[2]+=c;s[3]+=d;s[4]+=e;s[5]+=f;s[6]+=g;s[7]+=h;
}
kernel void mine(device uint *out [[buffer(0)]],constant uint *params [[buffer(1)]],uint i [[thread_position_in_grid]]){
 uint s[8],w[16]={};
 for(int j=0;j<8;j++)s[j]=params[j];
 for(int j=0;j<3;j++)w[j]=bs(params[j+8]);
 uint base=params[11];
 w[3]=bs(i+base);w[4]=0x80000000u;w[15]=640;
 block(s,w);
 for(int j=0;j<8;j++){w[j]=s[j];s[j]=IV[j];}
 w[8]=0x80000000u;for(int j=9;j<15;j++)w[j]=0;w[15]=256;
 block(s,w);out[i]=bs(s[7]);
}
