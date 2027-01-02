import json,itertools,ctypes,random
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=json.loads((HERE/'profiles.json').read_text())
def i32(n): return ctypes.c_int32(n).value
def hash_name(name):
    a=b=0
    for c in name.strip().lower():
        i=spec['hashAlphabet'].find(c)
        if i<0:i=73
        for _ in range(16):
            a=i32(b-a*i+29946)
            b=i32(a+b*33214+i)
    return abs(a)%16384
def vector(name,level,strength,intelligence,agility,gold):
    h=hash_name(name)
    check=abs(i32((strength-level)*level*(intelligence+gold)+h*(gold-intelligence)+intelligence*(agility*agility-level)-(gold-intelligence)*intelligence))%4096
    values=[level,strength,intelligence,agility,gold,check,h]
    bits=''.join(f'{v:0{w}b}' for v,w in zip(values,[7,8,8,8,15,12,14]))
    a=spec['alphabet']+'~'
    code=''.join(a[int(bits[i:i+6][::-1],2)] for i in range(0,72,6))
    return dict(name=name,level=level,str=strength,int=intelligence,agi=agility,gold=gold,hash=h,checksum=check,code=code[:6]+'-'+code[6:])
vs=[vector('Godrick',1,20,15,15,0),vector('MOCHI',60,138,74,74,8500),vector('Player_7',100,255,255,255,20000),vector('Test.Name!',23,64,37,37,1234)]
rng=random.Random(171)
for _ in range(5000):
    v=vector('MochiTest',rng.randrange(1,101),rng.randrange(256),rng.randrange(256),rng.randrange(256),rng.randrange(20001))
    if v['code'].count('~')==1:
        vs.append(v);break
assert any('~' in v['code'] for v in vs)
if __name__=='__main__':
    target=HERE/'source_vectors.json'
    if target.exists():assert json.loads(target.read_text())==vs
    else:target.write_text(json.dumps(vs,indent=2)+'\n')
    print('Independent source vectors verified:',len(vs))
