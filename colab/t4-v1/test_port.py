from studio import *
m=read(M)
assert sum(x['bytes'] for x in m['artifacts'].values())==25817073302
assert len(m['inputs'])==len(m['artifacts'])==len(m['templates'])==8
for x in [*m['inputs'].values(),*m['artifacts'].values()]:assert re.fullmatch('[a-f0-9]{64}',x['sha256'])
for phase,h in m['templates'].items():
 p=BASE/'dgl'/(phase+'.dgl');assert sha(p)==h
 s=render(p.read_text(),Path('/content/models'),Path('/content/run'),'Original character stepping forward')
 assert '@' not in s and 'params_backend = "cpu"' not in s
 for n in re.findall('/content/models/([^"]+)',s):assert n in m['artifacts']
 if phase.startswith('step'):
  i=int(phase[-1]);side=m['recipe']['experts'][i-1]
  assert side+'-candidate.gguf' in s and side+'_noise_model.safetensors' in s and side+'-physalign-native.safetensors' in s
  assert f'sigmas[{i-1}:{i+1}]' in s and 'weights = [1.0, 0.5]' in s and 'require_match = true' in s
assert route(75,13312,8192,30000,114688)
for v in [(80,14000,9000,30000,114688),(75,13311,8192,30000,114688),(75,14000,8100,30000,114688),(75,14000,9000,20000,100000)]:
 assert not route(*v)
for text in ['','" escape','line\nbreak']:
 try:render('@PROMPT@',Path('/a'),Path('/b'),text)
 except ValueError:continue
 raise AssertionError('bad input')
print('8 template hashes, 16 artifacts/sources, 4 adapter pairs, admission and input rejection passed')
