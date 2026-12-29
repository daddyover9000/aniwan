"""Worldsmith Studio v1. Prepare reviewed cues, never launch an engine."""
import hashlib,json,os,re,subprocess,tempfile
from pathlib import Path
QUALITY=dict(width=512,height=640,frames=17,fps=8,steps=4,seed=42,shift=3,
             sampler='euler',precision='original',seko=1.0,physalign=0.5)
QUIET={'Neutral':'Hold a stable composition. No contact.',
       'Noncontact':'Keep visible separation throughout the action.',
       'Locomotion':'Transfer weight through planted feet. No collision.',
       'PowerUp':'Show a continuous change in light and silhouette without contact.'}
def need(ok):
    if not ok:raise ValueError('held: invalid or unverified input')
def raw(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(h):need(isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h))
def policy(binary,binary_sha,s):
    pin(binary_sha)
    need(binary.is_file() and not binary.is_symlink() and sha(binary.read_bytes())==binary_sha)
    out=subprocess.run([str(binary.resolve())],input=raw(s),stdout=subprocess.PIPE,check=True,timeout=3)
    return json.loads(out.stdout)
def prepare(shot,source,previous,review,review_pin,binary,binary_sha):
    pin(review_pin)
    need(sha(raw(review))==review_pin and review==dict(approved=True,shot=sha(raw(shot)),previous=sha(raw(previous)),policy=binary_sha,scope='cue-only'))
    need(review['approved'] is True and type(shot['prompt']) is str and 0<len(shot['prompt'].strip())<=2048)
    need(raw(shot['quality'])==raw(QUALITY) and shot['source_kind'] in ('original','licensed','user-upload'))
    need(shot['source_authorized'] is True and type(source) is bytes and source and sha(source)==shot['source'])
    need(type(shot['number']) is int and shot['number']>=1)
    i=shot['intent']
    prior='None'
    if shot['number']==1:need(previous is None)
    else:
        need(previous['number']==shot['number']-1 and previous['accepted'] is True and previous['end']==shot['source'])
        if i.startswith('Reaction'):prior=previous['last_from']
    a,b=shot['first'],shot['second']
    need(all(type(x) is int and 0<=x<=16 for x in (a,b)))
    wire=dict(intent=i,first=a,second=b,prior=prior,source_verified=True,continuity_verified=True,approved=True,native=True)
    d=policy(binary,binary_sha,wire)
    need(d['valid'] is True)
    if i in QUIET:cue=QUIET[i]
    elif i in ('ReactionLeft','ReactionRight'):
        need(d['reacts'] in ('Left','Right'))
        cue=d['reacts']+' subject recovers from the prior impact. No new strike.'
    else:
        def beat(side,frame):
            need(side in ('Left','Right'))
            other='Right' if side=='Left' else 'Left'
            return f'Frame {frame+1}: {side} initiates contact. {other} yields after impact. Show separation and recovery.'
        cue=beat(d['first_from'],a)
        if b:cue+=' '+beat(d['second_from'],b)
    return dict(prompt=shot['prompt'].strip()+' '+cue,decision=d,review=review_pin,policy=binary_sha,number=shot['number'])
def timeline(shots):
    """Hash lists identify decoded RGB frames, with a single shared endpoint."""
    seen=set()
    result=[]
    for segment in shots:
        need(len(segment)==17)
        if result:need(segment[0]==result[-1])
        for h in segment[1 if result else 0:]:
            pin(h)
            need(h not in seen)
            seen.add(h)
            result.append(h)
    need(len(result)>=481)
    return result
def save(root,receipt):
    data=raw(receipt)
    need(len(data)<=65536)
    h=sha(data)
    dest=root/(h+'.json')
    with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.link(f.name,dest)
    os.unlink(f.name)
    need(sha(dest.read_bytes())==h)
    return h
def restore(root,h,review_pin,binary_sha):
    for v in (h,review_pin,binary_sha):pin(v)
    p=root/(h+'.json')
    need(not p.is_symlink() and p.stat().st_size<=65536)
    data=p.read_bytes()
    need(sha(data)==h)
    r=json.loads(data)
    need(r['review']==review_pin and r['policy']==binary_sha and r['decision']['valid'] is True)
    return r
