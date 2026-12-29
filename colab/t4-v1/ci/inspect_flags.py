import json,sys,re
commands=[r['command'] for r in json.load(open(sys.argv[1])) if r['file'].endswith('.cu')]
if not commands:raise SystemExit('no CUDA translation units')
for c in commands:
 if 'sm_75' not in c or set(re.findall(r'(?:sm|compute)_([0-9]+[a-z]?)',c))!={'75'} or 'thirdparty/cutlass/include' in c:
  raise SystemExit('unexpected device code or CUTLASS include')
print(len(commands),'SM75 CUDA compilation units')
