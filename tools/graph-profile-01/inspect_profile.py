import sys,json
def read(lines,status):
 def need(v):
  if not v:raise ValueError('incomplete, incompatible or non-streaming profile')
 need(status==78)
 rows=[]; r=None; done=False
 for line in lines:
  if not line.startswith('AW '):continue
  need(not done)
  _,kind,*a=line.split()
  if kind=='BEGIN':
   i,c,o,w,l=map(int,a)
   need(r is None and i==len(rows)<42 and min(c,o,w,l)>=0 and l<=w)
   r=dict(index=i,incoming=c,outgoing=o,logical_weights=w,last_use=l,buffers={},keys=[])
  elif kind=='BUF':
   b,n=a
   need(r is not None and b not in r['buffers'] and int(n)>=0)
   r['buffers'][b]=int(n)
  elif kind=='OP':
   need(r is not None and a[:2]==['FLASH','CUDA0'])
   d,n,h,b,k=map(int,a[2:])
   need((d,n,h,b)==(128,31680,40,1) and k>0)
   r['keys'].append(k)
  elif kind=='END':
   i,n,s=map(int,a)
   need(r is not None and i==r['index'] and 0<=s<=n and n>0 and r['buffers'].get('CUDA0')==n)
   if 1<=i<=40:need(r['keys'].count(31680)==1 and len(r['keys'])>=2)
   r.update(workspace=n,included_scratch=s)
   rows.append(r);r=None
  elif kind=='DONE':need(a==['42'] and len(rows)==42 and r is None);done=True
  else:need(False)
 need(done)
 return dict(admitted=False,reason='physical residency and guard still required',segments=rows)
if __name__=='__main__':
 with open(sys.argv[1]) as f:print(json.dumps(read(f,int(sys.argv[2]))))
