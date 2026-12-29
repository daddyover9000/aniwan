import argparse,os,sys,time,logging,fcntl,re
from pathlib import Path
from mirror import target,verified,room,install,check,plan
from stage import PHASES
def pull(repo,rev,folder,files,api,get):
    target(repo)
    check(re.fullmatch('[a-f0-9]{40}',rev))
    info=api.model_info(repo,revision=rev,files_metadata=True,token=False)
    check(info.sha==rev and info.private is False and not info.gated)
    entries={x.rfilename:x for x in info.siblings}
    for name,row in list(plan())[-1][2].items():verified(entries[name],row)
    folder.mkdir(mode=0o700,exist_ok=True)
    check(not folder.is_symlink() and not (folder.stat().st_mode&0o077))
    with (folder/'stage.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for name,row in files.items():
            p=folder/name
            start=time.monotonic()
            fetched=False
            if not os.path.lexists(p):
                room(folder,row['bytes'])
                got=get(repo_id=repo,filename=name,revision=rev,endpoint='https://huggingface.co',local_dir=str(folder),token=False)
                check(Path(got).resolve()==p.resolve())
                fetched=True
            transfer=time.monotonic()-start
            install.install(folder,{'files':{name:row}},verify=True)
            print(name,row['bytes'],'fetch' if fetched else 'existing',round(transfer,3),'verify',round(time.monotonic()-start-transfer,3),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('repo')
    a.add_argument('revision')
    a.add_argument('folder',type=Path)
    a.add_argument('--through',choices=PHASES,default='decode')
    o=a.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        from huggingface_hub import HfApi,hf_hub_download
        files={p:f for p,_,f in plan()}[o.through]
        pull(o.repo,o.revision,o.folder,files,HfApi(endpoint='https://huggingface.co'),hf_hub_download)
    except Exception as exc:sys.exit('Download held: '+type(exc).__name__)
