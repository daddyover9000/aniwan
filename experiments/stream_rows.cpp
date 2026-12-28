#include "ggml.h"
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <fstream>
#include <vector>
#include <cmath>
#include <iostream>
using F=std::vector<float>;using B=std::vector<unsigned char>;
void ck(bool x){if(!x)throw std::runtime_error("invalid row or output");}
void dec(ggml_type t,const B& b,F& x){if(t==GGML_TYPE_F32)std::memcpy(x.data(),b.data(),b.size());else{auto f=ggml_get_type_traits(t)->to_float;ck(f);f(b.data(),x.data(),x.size());}for(float v:x)ck(std::isfinite(v));}
void rd(std::ifstream& f,B& b){f.read(reinterpret_cast<char*>(b.data()),b.size());ck(size_t(f.gcount())==b.size());}
int main(int argc,char**v){try{ck(argc==12);auto ta=(ggml_type)atoi(v[3]),tb=(ggml_type)atoi(v[6]),to=(ggml_type)atoi(v[9]);size_t n=std::stoull(v[7]),rows=std::stoull(v[8]);float alpha=std::stof(v[10]);ck(n&&n<=65536&&rows&&alpha>=0&&alpha<=1&&n%ggml_blck_size(ta)==0&&n%ggml_blck_size(tb)==0&&n%ggml_blck_size(to)==0);
 std::ifstream a(v[1],std::ios::binary),b(v[4],std::ios::binary);a.seekg(std::stoull(v[2]));b.seekg(std::stoull(v[5]));std::ofstream out(v[11],std::ios::binary|std::ios::trunc);ck(a&&b&&out);
 B ba(ggml_row_size(ta,n)),bb(ggml_row_size(tb,n)),bo(ggml_row_size(to,n));F x(n),y(n),z(n),z2(n);long double delta=0,err=0;size_t values=0;
 for(size_t row=0;row<rows;row++){rd(a,ba);rd(b,bb);dec(ta,ba,x);dec(tb,bb,y);for(size_t j=0;j<n;j++)z[j]=(1-alpha)*x[j]+alpha*y[j];ck(ggml_quantize_chunk(to,z.data(),bo.data(),0,1,n,nullptr)==bo.size());out.write((char*)bo.data(),bo.size());ck(out.good());dec(to,bo,z2);for(size_t j=0;j<n;j++){double d=z[j]-x[j],e=z[j]-z2[j];delta+=d*d;err+=e*e;}values+=n;}
 out.flush();ck(out.good());std::cout<<"{\"rows\":"<<rows<<",\"values\":"<<values<<",\"delta_rms\":"<<sqrt(double(delta/values))<<",\"requant_rms\":"<<sqrt(double(err/values))<<"}\n";
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
