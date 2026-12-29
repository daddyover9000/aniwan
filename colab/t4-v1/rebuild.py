"""Offline reconstruction. Inputs must be authenticated by the pinned digest first."""
import json,math,os,struct,sys,subprocess as sp
from pathlib import Path
from studio import need,read,sha,M
spec=read(M)
def text(b):return struct.pack('<Q',len(b))+b
def header(f):
 def u(fmt):return struct.unpack('<'+fmt,f.read(struct.calcsize('<'+fmt)))[0]
 def st():
  n=u('Q');need(0<n<4096,'string');return f.read(n)
 first=f.read(24);need(first==struct.pack('<4sIQQ',b'GGUF',3,1095,3),'parent format')
 for _ in range(3):
  st();k=u('I');need(k in (4,8),'metadata');st() if k==8 else u('I')
 end=f.tell();f.seek(24);md=f.read(end-24);rows={}
 for _ in range(1095):
  key=st().decode();n=u('I');need(0<n<=5 and key not in rows,'tensor')
  shape=tuple(u('Q') for _ in range(n));rows[key]=(shape,u('I'),u('Q'))
 return md,rows,(f.tell()+31)//32*32
def recipe(side,a,b):
 md,A,ax=header(a);_,B,bx=header(b)
 need(A.keys()==B.keys(),'names')
 h=bytearray(struct.pack('<4sIQQ',b'GGUF',3,1095,4)+md+text(b'general.name')+struct.pack('<I',8)+text(f'Alley Desk Wan-AnimeGen I2V {side} selective alpha25'.encode()))
 pos=0;parts=[];sel=spec['artifacts'][side+'-candidate.gguf']['selected_ggml_types']
 for name,(shape,k,off) in A.items():
  dims,j,y=B[name];need(shape==dims,'shape')
  target=sel.get(name,k);n=math.prod(shape)
  num,den={0:(4,1),1:(2,1),8:(34,32),12:(144,256),13:(176,256)}[target]
  need(n%den==0,'block');size=n//den*num
  h+=text(name.encode())+struct.pack('<I',len(shape))+struct.pack('<'+'Q'*len(shape),*shape)+struct.pack('<IQ',target,pos)
  blend=name in sel
  if blend:need(k==j==12 and len(shape)==2,'selected dtype')
  parts.append((ax+off,bx+y,shape,target,size,blend));pos+=(size+31)//32*32
 h+=bytes(-len(h)%32);need(len(h)+pos==spec['artifacts'][side+'-candidate.gguf']['bytes'],'layout')
 return h,parts
def adapter(f,phys):
 n=struct.unpack('<Q',f.read(8))[0];need(0<n<16000000,'header')
 src=json.loads(f.read(n));dst={};tail=b''
 if not phys:dst={'diffusion_model.'+k:v for k,v in src.items()}
 else:
  meta=json.loads(src.pop('__metadata__')['lora_adapter_metadata']);need(meta['r']==meta['lora_alpha']==32,'rank')
  mods=set();last=0
  for k,v in sorted(src.items(),key=lambda x:x[1]['data_offsets'][0]):
   prefix,layer,rest=k.split('.',2);part,ab=rest.rsplit('.lora_',1)
   for x,y in [('attn1','self_attn'),('attn2','cross_attn'),('to_out.0','o'),('to_q','q'),('to_k','k'),('to_v','v'),('ffn.net.0.proj','ffn.0'),('ffn.net.2','ffn.2')]:part=part.replace(x,y)
   m=f'diffusion_model.{prefix}.{layer}.{part}';mods.add(m)
   need(v['data_offsets'][0]==last,'offset');last=v['data_offsets'][1]
   dst[m+{'A.weight':'.lora_down.weight','B.weight':'.lora_up.weight'}[ab]]=v
  need(len(mods)==400 and len(dst)==800,'mapping')
  for m in sorted(mods):
   dst[m+'.alpha']=dict(dtype='I64',shape=[],data_offsets=[last,last+8]);last+=8
  dst['__metadata__']={'format':'pt'};tail=struct.pack('<q',32)*400
 b=json.dumps(dst,separators=(',',':')).encode();b+=b' '*(-len(b)%8)
 return text(b),tail
def copy(f,o,n):
 while n:
  b=f.read(min(1048576,n));need(b,'EOF');o.write(b);n-=len(b)
def main(folder,side,kind):
 need(side in ('high','low') and kind in ('expert','seko','phys'),'role')
 def parent(role):
  z=spec['inputs'][side+'-'+role];p=folder/Path(z['path']).name
  if role=='phys':p=folder/(side+'-original.safetensors')
  if role=='i2v-lora':p=folder/('source-'+p.name)
  need(p.stat().st_size==z['bytes'] and sha(p)==z['sha256'],'source identity');return p
 target=folder/(side+{'expert':'-candidate.gguf','seko':'_noise_model.safetensors','phys':'-physalign-native.safetensors'}[kind]);tmp=target.with_suffix('.partial-'+kind)
 need(not target.exists(),'already exists')
 with tmp.open('xb') as o:
  if kind=='expert':
   pa=parent('i2v');pb=parent('anime')
   with pa.open('rb') as a,pb.open('rb') as b:
    h,parts=recipe(side,a,b);o.write(h)
    for x,y,dims,t,n,blend in parts:
     if blend:
      o.flush();start=o.tell()
      sp.run([str(Path(__file__).resolve().with_name('rows')),str(pa),str(x),str(pb),str(y),str(dims[0]),str(dims[1]),str(t)],stdout=o,check=True)
      need(o.tell()-start==n,'row output')
     else:a.seek(x);copy(a,o,n)
     o.write(bytes(-n%32))
  else:
   p=parent('phys' if kind=='phys' else 'i2v-lora')
   with p.open('rb') as f:
    h,tail=adapter(f,kind=='phys');o.write(h);copy(f,o,p.stat().st_size-f.tell());o.write(tail)
  o.flush();os.fsync(o.fileno())
 z=spec['artifacts'][target.name];need(tmp.stat().st_size==z['bytes'] and sha(tmp)==z['sha256'],'reconstruction differs, quarantine')
 os.link(tmp,target)
if __name__=='__main__':main(Path(sys.argv[1]),*sys.argv[2:])
