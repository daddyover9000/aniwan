"""Private transport only. Commit marker is written last."""
import os, re, uuid, tempfile, shutil
from pathlib import Path
from checkpoints import pack, restore, digest, check, PHASES

def sync(p):
    with p.open('rb') as f:
        os.fsync(f.fileno())

def save(job, root, shot, phase):
    check(re.fullmatch('[A-Za-z0-9_-]{1,64}', shot) and phase in PHASES)
    check(root.is_dir() and not root.is_symlink())
    dest=root/shot
    dest.mkdir(mode=0o700,exist_ok=True)
    check(not dest.is_symlink())
    version=dest/(phase+'-'+uuid.uuid4().hex)
    version.mkdir(mode=0o700)
    part=version/'pending.part'
    final=version/'checkpoint.zip'
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'local.zip'
        pin=pack(job,src,phase)
        with src.open('rb') as inp,part.open('xb') as out:
            shutil.copyfileobj(inp,out,1048576)
            out.flush()
            os.fsync(out.fileno())
        check(digest(part)==pin)
        os.replace(part,final)
        check(digest(final)==pin)
    marker=version/'pending.sha'
    marker.write_text(pin+'\n')
    sync(marker)
    os.replace(marker,version/'COMMITTED')
    check((version/'COMMITTED').read_text()==pin+'\n')
    return version,pin

def recover(version,pin,job):
    check(re.fullmatch('[a-f0-9]{64}',pin) and not version.is_symlink())
    marker=version/'COMMITTED'
    check(marker.is_file() and not marker.is_symlink() and marker.stat().st_size==65 and marker.read_text()==pin+'\n')
    check(not os.path.lexists(job))
    with tempfile.TemporaryDirectory(dir=job.parent) as tmp:
        dest=Path(tmp)/'verified'
        result=restore(version/'checkpoint.zip',dest,pin)
        check(not os.path.lexists(job))
        os.rename(dest,job)
    return result
