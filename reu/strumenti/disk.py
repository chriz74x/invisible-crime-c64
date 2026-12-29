from pathlib import Path
class Disk:
 def __init__(self,p): self.b=bytearray(Path(p).read_bytes()); self.d={}
 def off(self,t,s):return (sum(21 if i<=17 else 19 if i<=24 else 18 if i<=30 else 17 for i in range(1,t))+s)*256
 def entries(self):
  t,s=18,1
  while t:
   o=self.off(t,s)
   for i in range(8):
    p=o+2+i*32
    if self.b[p]&7: yield bytes(self.b[p+3:p+19]).rstrip(b'\xa0').decode('ascii').lower(), self.b[p+1],self.b[p+2]
   t,s=self.b[o:o+2]
 def chain(self,n):
  t,s=next((t,s) for name,t,s in self.entries() if name==n)
  while t:
   o=self.off(t,s);t,s=self.b[o:o+2];yield o+2,254 if t else s-1
 def read(self,n):return b''.join(self.b[o:o+l] for o,l in self.chain(n))
 def write(self,n,data):
  assert len(data)==len(self.read(n));p=0
  for o,l in self.chain(n): self.b[o:o+l]=data[p:p+l];p+=l
 def mem(self):
  m=bytearray(65536)
  for i in range(11):
   d=self.read(f'd{i}');a=int.from_bytes(d[:2],'little');m[a:a+len(d)-2]=d[2:]
  return m
 def update(self,m):
  for i in range(11):
   n=f'd{i}';d=self.read(n);a=int.from_bytes(d[:2],'little');self.write(n,d[:2]+m[a:a+len(d)-2])
if __name__=='__main__':
 d=Disk('bench/F8C_11_UNIFY_ROWS.d64');m=d.mem();Path('mem.bin').write_bytes(m)
 for a,e in [(0x10a0,0x1100),(0x4840,0x48b4),(0x3d83,0x3d99),(0x18c4,0x18f0),(0xc080,0xc0a0),(0xb6a2,0xb6e7),(0xb71a,0xb74c),(0xaf7a,0xafd2),(0x4810,0x483a),(0x93a2,0x942e),(0xfe20,0xff4d)]:print(hex(a),m[a:e].hex(' '))
