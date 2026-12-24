# usage: hostcheck.py DIR KIND LOG ; exit 0 if the 10 minute window saw no host interference
import re,sys
from pathlib import Path
d,kind,plog=Path(sys.argv[1]),sys.argv[2],sys.argv[3]
sec=lambda t:sum(int(x)*m for x,m in zip(t.split(':'),(3600,60,1)))
q=[sec(l.split()[0]) for l in (d/plog).read_text().splitlines() if l.endswith(' tick query')]
lo,hi=q[0]-5,q[-1]
rows=[]
for l in (d/'load.txt').read_text().splitlines():
    f=l.split()
    if len(f)<13: continue
    rows.append((sec(f[0]),f[0],int(f[9]),int(f[12])))  # iowait, steal in 1/100 s
bad=[]
for a,b in zip(rows,rows[1:]):
    if b[0]<=lo or a[0]>=hi: continue
    if b[3]-a[3]>50: bad.append(f'{b[1]} steal {(b[3]-a[3])/100}s')
    if b[2]-a[2]>1000: bad.append(f'{b[1]} iowait {(b[2]-a[2])/100}s')
out=(d/kind/'server.out').read_text(errors='replace')
if "Can't keep up" in out: bad.append('server fell behind')
print(d,'DIRTY' if bad else 'CLEAN',bad); sys.exit(bool(bad))
