import unittest,tempfile,json
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace as S
import durable
from checkpoints import names,digest
from retrieve import pull
from mirror import target
REPO='Quincy518/aniwan-preview-1'
class Public(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p=p=Path(t.name)
        for n in names('encode'):(p/n).write_bytes(n.encode())
        (p/'encode.json').write_text(json.dumps(dict(phase='encode',previous=None,identity=['test'],log=digest(p/'encode.log'),script=digest(p/'encode.dgl'),outputs={n:digest(p/n) for n in ['crossattn.npy','vector.npy']})))
    def test_interruption(self):
        p=self.p
        v,h=durable.save(p,p,'s01','encode')
        with patch('durable.os.replace',side_effect=OSError('interruption')):
            with self.assertRaises(OSError):durable.save(p,p,'s01','encode')
        bad=next(d for d in (p/'s01').iterdir() if d!=v)
        with self.assertRaises(ValueError):durable.recover(bad,h,p/'bad')
        durable.recover(v,h,p/'restored')
        self.assertEqual(digest(p/'vector.npy'),digest(p/'restored/vector.npy'))
        (v/'checkpoint.zip').write_bytes(b'bad')
        with self.assertRaises(ValueError):durable.recover(v,h,p/'other')
        self.assertFalse((p/'other').exists())
    def test_anonymous(self):
        with self.assertRaises(ValueError):target('other/aniwan-preview-1')
        def info(*args,**kwargs):
            self.assertIs(kwargs['token'],False)
            return S(private=False,gated='auto',sha='a'*40)
        with self.assertRaises(ValueError):pull(REPO,'a'*40,self.p,{},S(model_info=info),None)
