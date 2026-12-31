import ctypes as c
import socket, json
from unittest.mock import patch
import miner as m

for temp,expected in [(85,True),(80,True),(75,False)]:
    with patch('subprocess.check_output',return_value=f'{temp} PMU tdie0'):
        m.thermal()
        assert m.paused == expected

job = ['id','ab'*32,'0abc','de',['12'*32],'20000000','1d00ffff','11223344',True]
h = m.header(job,'01020304')
for start,n in [(0,257),(2**32-131071,131071)]:
    hashes = [m.sha(h+i.to_bytes(4,'little')) for i in range(start,start+n)]
    record = min(hashes,key=lambda v:v[::-1])
    for target,expected in [(bytes(32),n),(record,hashes.index(record))]:
        for func,args in [(m.scan,[]),(m.metal,[c.byref(c.c_double())])]:
            best = c.create_string_buffer(b'\xff'*32,32)
            assert func(h,start,n,target,best,*args)==expected
            assert best.raw==record
print('ARM, Metal, limites e temperatura OK')
m.address='teste'
for i in [0,m.threads]:
    a,b=socket.socketpair()
    b.settimeout(4)
    target=(2**236).to_bytes(32,'little')
    m.current=(a,job,'01',4,target)
    original = m.send
    def capture(*args):
        original(*args)
        raise StopIteration
    with patch.object(m,'send',capture):
        try: m.worker(i)
        except StopIteration: pass
    msg=json.loads(b.makefile('rb').readline())
    m.current=None
    _,jid,extra,stamp,nonce=msg['params']
    assert msg['method']=='mining.submit' and int(extra,16)==i
    assert m.sha(m.header(job,'01'+extra)+bytes.fromhex(nonce)[::-1])[::-1]<=target[::-1]
    print('Share local válida',i)
