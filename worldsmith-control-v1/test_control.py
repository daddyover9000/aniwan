import os,tempfile,unittest
from control import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.src=b'generic-fixture'
        self.s=json.loads(Path('example.json').read_bytes())
        self.s.update(source=sha(self.src),source_authorized=True)
        self.prev=None
        self.bin=Path(os.environ.get('CONTROL_BIN','missing'))
        self.h=sha(self.bin.read_bytes()) if self.bin.exists() else '0'*64
    def call(self,approved=True):
        r=dict(approved=approved,shot=sha(raw(self.s)),previous=sha(raw(self.prev)),policy=self.h,scope='cue-only')
        return prepare(self.s,self.src,self.prev,r,sha(raw(r)),self.bin,self.h)
    def test_source(self):
        self.src=b'changed'
        with self.assertRaises(ValueError):self.call()
    def test_permission(self):
        self.s['source_authorized']=False
        with self.assertRaises(ValueError):self.call()
    def test_review(self):
        with self.assertRaises(ValueError):self.call(False)
    def test_quality(self):
        for k in QUALITY:
            self.s['quality']=dict(QUALITY,**{k:0})
            with self.assertRaises(ValueError):self.call()
    def test_boundary(self):
        self.s['number']=2
        self.prev=dict(number=1,accepted=True,end='b'*64)
        with self.assertRaises(ValueError):self.call()
    def test_time(self):
        frames=[sha(str(i).encode()) for i in range(481)]
        rows=[frames[i:i+17] for i in range(0,480,16)]
        self.assertEqual(timeline(rows),frames)
        with self.assertRaises(ValueError):timeline(rows[:-1])
        rows[1][0]=frames[4]
        with self.assertRaises(ValueError):timeline(rows)
        rows[1][0]=frames[16];rows[-1][10]=frames[5]
        with self.assertRaises(ValueError):timeline(rows)
    def test_restore(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            r=dict(review='a'*64,policy=self.h,decision=dict(valid=True))
            h=save(root,r)
            self.assertEqual(restore(root,h,r['review'],self.h),r)
            with self.assertRaises(ValueError):restore(root,h,'b'*64,self.h)
            (root/(h+'.json')).write_bytes(b'x')
            with self.assertRaises(ValueError):restore(root,h,r['review'],self.h)
    @unittest.skipUnless(os.environ.get('CONTROL_BIN'),'requires Blood binary')
    def test_native(self):
        for i in QUIET:
            self.s.update(intent=i)
            text=self.call()['prompt'].lower()
            for word in ['glove','left','right','initiates']:self.assertNotIn(word,text)
        for a,b in [('Left','Right'),('Right','Left')]:
            self.s.update(intent=a+'Contact',first=5,second=0,number=1)
            self.prev=None
            self.assertIn(a+' initiates',self.call()['prompt'])
            self.s.update(intent='Exchange'+a,second=11)
            self.assertIn(b+' initiates',self.call()['prompt'])
            self.s.update(intent='Reaction'+b,first=0,second=0,number=2)
            self.prev=dict(number=1,accepted=True,end=sha(self.src),last_from=a)
            self.assertIn(b+' subject',self.call()['prompt'])
            self.prev['last_from']=b
            with self.assertRaises(ValueError):self.call()
        self.s.update(intent='PowerUp',first=6)
        with self.assertRaises(ValueError):self.call()
