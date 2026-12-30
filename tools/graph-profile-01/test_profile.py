from inspect_profile import read
ops='AW OP FLASH CUDA0 128 31680 40 1 31680\nAW OP FLASH CUDA0 128 31680 40 1 512\n'
log=''.join(f'AW BEGIN {i} 0 0 5 1\nAW BUF CUDA0 20\n'+(ops if 1<=i<=40 else '')+f'AW END {i} 20 3\n' for i in range(42))+'AW DONE 42\n'
assert read(log.splitlines(),78)['admitted'] is False
for a,b in [('DONE','STOP'),('FLASH','SOFTMAX'),('CUDA0','CPU'),('31680','6336'),('BEGIN 2 ','BEGIN 1 '),(' 20 3',' 20 21'),('AW DONE 42',''),(ops,'')]:
 try:read(log.replace(a,b,1).splitlines(),78)
 except ValueError:continue
 raise AssertionError(a)
print('PASS 42 rows, never admits, eight invalid profiles rejected')
