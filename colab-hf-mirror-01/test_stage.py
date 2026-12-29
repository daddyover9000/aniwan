import unittest,tempfile,zipfile,json,hashlib
from checkpoints import Path,pack,restore,digest,names
from stage import install,plan
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p=p=Path(t.name)
        self.z=p/'test.zip'
        for n in names('encode'):(p/n).write_bytes(n.encode())
        (p/'encode.json').write_text(json.dumps(dict(phase='encode',previous=None,identity=['fixture'],log=digest(p/'encode.log'),script=digest(p/'encode.dgl'),outputs={n:digest(p/n) for n in ['crossattn.npy','vector.npy']})))
    def test_plan(self):
        self.assertEqual([sum(x['bytes'] for x in files.values()) for _,_,files in plan()],[3655145312,3908960630,13022475222,23976531558,23976531558]+[25817073302]*3)
    def test_roundtrip(self):
        h=pack(self.p,self.z,'encode')
        restore(self.z,self.p/'copy',h)
        self.assertEqual(digest(self.p/'copy/vector.npy'),digest(self.p/'vector.npy'))
        with self.assertRaises(FileExistsError):restore(self.z,self.p/'copy',h)
    def test_tamper(self):
        h=pack(self.p,self.z,'encode')
        with zipfile.ZipFile(self.z,'a') as a:a.writestr('../escape','bad')
        for pin in [h,digest(self.z)]:
            with self.assertRaises(ValueError):restore(self.z,self.p/'bad',pin)
    def test_bad_output(self):
        (self.p/'vector.npy').write_bytes(b'wrong')
        with self.assertRaises(ValueError):pack(self.p,self.z,'encode')
    def test_resume(self):
        p=self.p
        def row(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        m={'files':{'x.gguf':dict(**row(b'abcdef'),parts=[dict(name='a',**row(b'abc')),dict(name='b',**row(b'def'))])}}
        (p/'x.gguf.aniwan-incomplete').write_bytes(b'abcd')
        (p/'b').write_bytes(b'dxx')
        with self.assertRaises(ValueError):install.install(p,m,p)
        self.assertEqual((p/'x.gguf.aniwan-incomplete').read_bytes(),b'abc')
        (p/'b').write_bytes(b'def')
        install.install(p,m,p)
        install.install(p,m,verify=True)
        (p/'x.gguf').write_bytes(b'bad')
        with self.assertRaises(ValueError):install.install(p,m,verify=True)
