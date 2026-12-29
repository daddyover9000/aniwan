"""Assemble a private CUDA toolkit tree without installing a driver."""
import hashlib,json,pathlib,subprocess as sp,sys,shutil
P=pathlib.Path
def main():
 root=P(sys.argv[1]).resolve();root.mkdir()
 manifest=json.loads(P(__file__).with_name('cuda.json').read_text())
 for name,item in manifest.items():
  if shutil.disk_usage(root).free<5*1024**3:raise SystemExit('insufficient runner space')
  path=root/(name+'.tar.xz')
  sp.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','900','--retry','2','--max-filesize',str(item['bytes']),'-o',path,'https://developer.download.nvidia.com/compute/cuda/redist/'+item['path']],check=True)
  with path.open('rb') as f:checksum=hashlib.file_digest(f,'sha256').hexdigest()
  if path.stat().st_size!=item['bytes'] or checksum!=item['sha256']:raise SystemExit('CUDA digest failure '+name)
  sp.run(['tar','-xJf',path,'--strip-components=1','--no-same-owner','-C',root],check=True)
  for lic in root.glob('LICENSE*'):
   dest=root/'notices';dest.mkdir(exist_ok=True);lic.rename(dest/(name+'-'+lic.name))
  path.unlink()
 if not (root/'lib64').exists():(root/'lib64').symlink_to('lib')
 for x in ['bin/nvcc','bin/cuobjdump','include/cuda.h','include/cublas_v2.h','lib64/stubs/libcuda.so','nvvm/libdevice/libdevice.10.bc']:
  if not (root/x).is_file():raise SystemExit('missing toolkit component '+x)
if __name__=='__main__':main()
