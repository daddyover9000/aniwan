import os,re,sys,tempfile,shutil,hashlib,logging
from pathlib import Path
from stage import ROOT,install,plan,check
DOCS=['NOTICE.md','manifest.json','release.json','licenses/Apache-2.0.txt',
      'licenses/Wan-AI--Wan2.1-I2V-14B-480P--LICENSE.txt','licenses/aidealab--AnimeGen-I2V--LICENSE',
      'licenses/off-grid-ai--Video-Companions-GGUF--LICENSE.txt','licenses/off-grid-ai--Video-Companions-GGUF--NOTICE','licenses/source-evidence.json']
def target(repo):
    check(repo=='Quincy518/aniwan-preview-1')
    return repo
def verified(entry,row):
    check(entry.size==row['bytes'] and entry.lfs and entry.lfs.sha256==row['sha256'])
def room(path,n):
    d=shutil.disk_usage(path)
    check(d.free>=n+max(2*1024**3,d.total//5))
def publish(api,add,repo,files,scratch):
    target(repo)
    docs={n:ROOT/n for n in DOCS}
    docs['README.md']=ROOT/'CARD.md'
    def state(expected=None):
        m=api.model_info(repo,files_metadata=True)
        check(m.private is False and not m.gated and re.fullmatch('[a-f0-9]{40}',m.sha) and (expected is None or m.sha==expected))
        entries={v.rfilename:v for v in m.siblings}
        check(set(entries)<=set(files)|set(docs)|{'.gitattributes'})
        for name in files.keys() & entries.keys():verified(entries[name],files[name])
        return m.sha,entries
    rev,entries=state()
    def commit(items):
        result=api.create_commit(repo_id=repo,parent_commit=rev,operations=[add(path_in_repo=n,path_or_fileobj=str(p)) for n,p in items.items()],commit_message='Verified AniWan preview.1 mirror')
        return state(result.oid)
    existing=set(docs)&set(entries)
    if existing=={'README.md'} and rev=='55fe9771f2f96b38fb41054011cf5f4cb74f6af0':
        check(set(entries)=={'.gitattributes','README.md'})
        rev,entries=commit(docs)
    elif existing:
        check(existing==set(docs))
    else:
        check(not set(files)&set(entries))
        rev,entries=commit(docs)
    for n,p in docs.items():
        b=p.read_bytes()
        check(entries[n].blob_id==hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
    for name,row in files.items():
        if name in entries:continue
        print('starting',name,row['bytes'],'free disk',shutil.disk_usage(scratch).free,flush=True)
        room(scratch,row['bytes'])
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            install.install(Path(tmp),{'files':{name:row}})
            rev,entries=commit({name:Path(tmp)/name})
            verified(entries[name],row)
            print('verified remote',name,flush=True)
    check(files.keys()<=entries.keys())
    print('COMPLETE',repo,rev)
if __name__=='__main__':
    logging.disable(logging.CRITICAL)
    try:
        e=os.environ
        check(e['GITHUB_REPOSITORY']==install.REPO and e['GITHUB_REF']=='refs/heads/main' and e['GITHUB_EVENT_NAME']=='workflow_dispatch')
        check(e['GITHUB_WORKFLOW_REF']==install.REPO+'/.github/workflows/aniwan-mirror.yml@refs/heads/main')
        check(not e.get('HF_TOKEN') and e.get('ACTIONS_ID_TOKEN_REQUEST_URL'))
        from huggingface_hub import HfApi,CommitOperationAdd
        publish(HfApi(endpoint='https://huggingface.co'),CommitOperationAdd,target(e['HF_OIDC_RESOURCE']),list(plan())[-1][2],Path(e['RUNNER_TEMP']))
    except Exception as exc:
        sys.exit('Mirror held: '+type(exc).__name__)
