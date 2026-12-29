import unittest,tempfile,hashlib,io
from unittest.mock import patch
from types import SimpleNamespace as S
from pathlib import Path
from mirror import publish,verified,target,plan,install
from retrieve import pull
def row(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def entry(k,r):return S(rfilename=k,size=r['bytes'],lfs=S(sha256=r['sha256']))
repo='Quincy518/aniwan-preview-1'
rev='a'*40
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p=Path(t.name)
        self.f={n:dict(**row(b'abcdef'),parts=[dict(name='p1',**row(b'abc')),dict(name='p2',**row(b'def'))]) for n in ['a.gguf','b.gguf']}
    def test_pins(self):
        f=list(plan())[-1][2]
        self.assertEqual((len(f),sum(len(r['parts']) for r in f.values()),sum(r['bytes'] for r in f.values())),(8,17,25817073302))
    def test_scope(self):
        with self.assertRaises(ValueError):target('other/../model')
        with self.assertRaises(ValueError):pull(repo,'main',self.p,self.f,None,None)
        with self.assertRaises(ValueError):verified(entry('x',row(b'x')),row(b'y'))
    def test_private(self):
        with self.assertRaises(ValueError):publish(S(model_info=lambda *a,**kw:S(private=True)),S,repo,self.f,self.p)
    def test_mirror(self):
        entries={'README.md':S(rfilename='README.md'),'.gitattributes':S(rfilename='.gitattributes')}
        def commit(**kw):
            for op in kw['operations']:
                k=op.path_in_repo
                b=Path(op.path_or_fileobj).read_bytes()
                if k in self.f:self.assertEqual(len(list(self.p.glob('*/*.gguf'))),1)
                e=entry(k,row(b))
                e.blob_id=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
                entries[k]=e
            return S(oid=rev)
        api=S(model_info=lambda *a,**kw:S(private=False,gated=False,sha=('55fe9771f2f96b38fb41054011cf5f4cb74f6af0' if len(entries)==2 else rev),siblings=list(entries.values())),create_commit=commit)
        with patch('builtins.print'),patch.object(install,'fetch',side_effect=lambda x,o:io.BytesIO({'p1':b'abc','p2':b'def'}[x['name']][o:])) as fetch:
            for _ in range(2):publish(api,S,repo,self.f,self.p)
            self.assertEqual(fetch.call_count,4)
        self.assertFalse(list(self.p.iterdir()))
    def test_download(self):
        api=S(model_info=lambda *a,**kw:S(private=False,gated=False,sha=rev,siblings=[entry(k,r) for k,r in self.f.items()]))
        def get(**kw):
            self.assertIs(kw["token"],False)
            p=self.p/kw['filename']
            p.write_bytes(b'abcdef')
            return p
        with patch('retrieve.plan',return_value=[('all',[],self.f)]):
            pull(repo,rev,self.p,self.f,api,get)
            pull(repo,rev,self.p,self.f,api,None)
            (self.p/'a.gguf').write_bytes(b'abcdeX')
            with self.assertRaises(ValueError):pull(repo,rev,self.p,self.f,api,None)
    def test_bad_part(self):
        with patch.object(install,'fetch',return_value=io.BytesIO(b'bad')):
            with self.assertRaises(ValueError):install.install(self.p,{'files':self.f})
        self.assertFalse((self.p/'a.gguf').exists())
