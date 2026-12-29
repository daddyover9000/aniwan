#include "ggml.h"
#include <vector>
#include <fstream>
#include <cstdio>
#include <cmath>
#include <cstdlib>
int main(int argc,char**argv){
 if(argc!=8)return 1;
 std::ifstream a(argv[1],std::ios::binary),b(argv[3],std::ios::binary);
 a.seekg(std::stoll(argv[2]));b.seekg(std::stoll(argv[4]));
 int n=std::stoi(argv[5]),rows=std::stoi(argv[6]),t=std::stoi(argv[7]);
 if(n<=0||n>65536||n%256||rows<=0||rows>65536||(t!=1&&t!=8))return 2;
 auto type=static_cast<ggml_type>(t);auto decode=ggml_get_type_traits(GGML_TYPE_Q4_K)->to_float;
 std::vector<unsigned char> q(ggml_row_size(GGML_TYPE_Q4_K,n)),out(ggml_row_size(type,n));
 std::vector<float>x(n),y(n);
 for(int r=0;r<rows;r++){
  if(!a.read((char*)q.data(),q.size()))return 3;
  decode(q.data(),x.data(),n);
  if(!b.read((char*)q.data(),q.size()))return 4;
  decode(q.data(),y.data(),n);
  for(int i=0;i<n;i++){x[i]=.75f*x[i]+.25f*y[i];if(!std::isfinite(x[i]))return 5;}
  if(ggml_quantize_chunk(type,x.data(),out.data(),0,1,n,nullptr)!=out.size()||fwrite(out.data(),1,out.size(),stdout)!=out.size())return 6;
 }
 return fflush(stdout)!=0;
}
