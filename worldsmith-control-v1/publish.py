"""Manual CI only. No model operations other than metadata checks."""
import os,hashlib,json,logging
from pathlib import Path
from huggingface_hub import HfApi,CommitOperationAdd
logging.disable(logging.CRITICAL)
repo='Quincy518/aniwan-preview-1'
base='f06670c34bb54a6978c23dd4a05504bd5448be6c'
def need(t):
    if not t:raise ValueError('publication held')
def main():
    e=os.environ
    need(e['HF_OIDC_RESOURCE']==repo and e['GITHUB_EVENT_NAME']=='workflow_dispatch' and not e.get('HF_TOKEN'))
    need(e['GITHUB_WORKFLOW_REF']=='daddyover9000/aniwan/.github/workflows/aniwan-mirror.yml@refs/heads/main')
    api=HfApi(endpoint='https://huggingface.co')
    def state(sha):
        m=api.model_info(repo,files_metadata=True)
        need(m.private is False and not m.gated and m.sha==sha)
        entries={f.rfilename:f for f in m.siblings}
        for n,row in json.loads(Path('../colab-hf-mirror-01/release.json').read_bytes())['files'].items():
            need(entries[n].size==row['bytes'] and entries[n].lfs.sha256==row['sha256'])
        return entries
    before=state(base)
    files={}
    for n in ['README.md','control.py','test_control.py','example.json','policy/package.blood','policy/src/shot.blood','ci.sh','SHA256SUMS']:
        p=Path(n)
        key='worldsmith-control-v1/'+n
        need(not p.is_symlink() and p.is_file() and p.stat().st_size<65536 and key not in before)
        files[key]=p.read_bytes()
    out=api.create_commit(repo_id=repo,parent_commit=base,commit_message='Add Worldsmith Studio v1 control source and synthetic tests',operations=[CommitOperationAdd(path_in_repo=k,path_or_fileobj=v) for k,v in files.items()])
    after=state(out.oid)
    for k,v in files.items():
        need(after[k].blob_id==hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest())
    print('Verified',out.oid)
if __name__=='__main__':
    try:main()
    except Exception as exc:raise SystemExit(type(exc).__name__)
