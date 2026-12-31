import fcntl, subprocess
import ctypes as c
import hashlib, itertools, json, math, os, re, socket, sys, threading, time
from fractions import Fraction

scan = c.CDLL('./scan.dylib').scan
scan.argtypes = [c.c_char_p, c.c_uint32, c.c_uint32, c.c_char_p, c.c_void_p]
scan.restype = c.c_uint32
raw = bytes.fromhex
D1 = 0xffff << 208
budget = (os.cpu_count() or 1) / 4
threads = math.ceil(budget)
duty = budget / threads
best = [c.create_string_buffer(bytes([255])*32,32) for _ in range(threads)]
counts = [0]*threads
ids = itertools.count(1)
lock = threading.Lock()
current = None
pending = {}
clock = time.monotonic

def sha(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def header(job, extra):
    jid, prev, a, b, branches, version, bits, stamp, clean = job
    root = sha(raw(a + extra + b))
    for branch in branches:
        root = sha(root + raw(branch))
    words = b''.join(raw(prev[i:i+8])[::-1] for i in range(0,64,8))
    h = raw(version)[::-1] + words + root + raw(stamp)[::-1] + raw(bits)[::-1]
    if len(h)!=76 or len(prev)!=64:
        raise ValueError('Cabeçalho inválido')
    return h

def send(conn, method, params):
    with lock:
        n = next(ids)
        pending[n] = method
        conn.sendall((json.dumps(dict(id=n, method=method, params=params))+'\n').encode())

def worker(i):
    while True:
        task = current
        if task is None:
            time.sleep(.05)
            continue
        conn, job, ex1, size, target = task
        for x in range(i, 1 << (8*size), threads):
            if current is not task:
                break
            ex2 = x.to_bytes(size,'big').hex()
            h = header(job, ex1+ex2)
            start = 0
            while current is task and start < 2**32:
                batch = min(65536, 2**32-start)
                t = clock()
                offset = scan(h,start,batch,target,best[i])
                elapsed = clock()-t
                done = min(batch,offset+1)
                counts[i] += done
                if offset < batch and conn and current is task:
                    nonce = '%08x' % (start+offset)
                    digest = sha(h + raw(nonce)[::-1])[::-1]
                    bits = raw(job[6])
                    limit = int.from_bytes(bits[1:],'big') << (8*(bits[0]-3))
                    candidate = int.from_bytes(digest,'big') <= limit
                    print('Enviando share',nonce)
                    try:
                        send(conn,'mining.submit',[address,job[0],ex2,job[7],nonce])
                    except OSError:
                        break
                    finally:
                        if candidate:
                            alert = 'BLOCO CANDIDATO (aguarda confirmação): https://mempool.space/block/' + digest.hex()
                            print('\a' + alert)
                            with open('candidatos.log','a') as log:
                                print(time.ctime(), alert, file=log)
                start += done
                time.sleep(elapsed*(1/duty-1))
            if current is task and not conn:
                break
        if current is task and conn:
            time.sleep(.1)

def session():
    global current
    with socket.create_connection(('stratum.ckpool.org',3333),timeout=15) as conn:
        conn.settimeout(180)
        pending.clear()
        send(conn,'mining.subscribe',['MacLoteria/1.0'])
        send(conn,'mining.authorize',[address,'x'])
        diff = Fraction(1)
        sub = job = None
        auth = False
        with conn.makefile('rb') as stream:
            for line in stream:
                msg = json.loads(line)
                method = msg.get('method')
                p = msg.get('params')
                if method == 'mining.set_difficulty':
                    diff = Fraction(str(p[0]))
                    if diff<=0: raise ValueError('Dificuldade inválida')
                    continue
                if method == 'mining.notify':
                    job = p
                    bits = raw(job[6])
                    network = int.from_bytes(bits[1:],'big') << (8*(bits[0]-3))
                    target = max(network,int(D1/diff)).to_bytes(32,'little')
                elif method == 'mining.set_extranonce':
                    sub = p
                elif method:
                    continue
                else:
                    op = pending.pop(msg.get('id'),None)
                    result = msg.get('result')
                    if op == 'mining.submit':
                        status('Share aceita' if result else 'Share rejeitada',msg.get('error'))
                        continue
                    if not result:
                        sys.exit('Pool recusou a conexão: '+str(msg.get('error')))
                    if op == 'mining.subscribe':
                        sub = result[1:3]
                    elif op == 'mining.authorize':
                        auth = True
                        status('Autorizado pelo CKPool')
                    else:
                        continue
                if auth and job and sub:
                    ex1,size = sub
                    if not 1<=size<=16: raise ValueError('Extranonce inválido')
                    header(job,ex1+'00'*size)
                    current = (conn,job,ex1,size,target)
            raise ConnectionError('Pool desconectou')

def report(seconds):
    t,cpu,n = clock(), time.process_time(),sum(counts)
    time.sleep(seconds)
    dt = clock()-t
    print('%.2f MH/s | %.1f%% da CPU total' % ((sum(counts)-n)/dt/1e6,
          100*(time.process_time()-cpu)/dt/(budget*4)))

def monitor():
    start = t = clock()
    n = cpu = 0
    temp = 'indisponível'
    while True:
        time.sleep(2)
        try:
            lines = subprocess.check_output(['./temperatura'],timeout=1,text=True).splitlines()
            temp = '%.1f °C' % max(float(l.split()[0]) for l in lines if 'PMU tdie' in l and 0<float(l.split()[0])<130)
        except (OSError,ValueError,subprocess.SubprocessError): pass
        now,total,used = clock(),sum(counts),time.process_time()
        speed = (total-n)/(now-t)/1e6
        pct = 100*(used-cpu)/(now-t)/(budget*4)
        t,n,cpu = now,total,used
        m,sec = divmod(int(now-start),60)
        h,m = divmod(m,60)
        value = min(int.from_bytes(b.raw,'little') for b in best)
        record = f'{D1/max(value,1):,.6g}' if total else '—'
        state = 'MINERANDO' if current else 'CONECTANDO'
        panel = f"""[1;33m  ₿  LOTTERY     /     BITCOIN SOLO     /     CKPOOL[0m
  ────────────────────────────────────────────────────
  {state:<16} {h:02}:{m:02}:{sec:02}             PID {os.getpid()}

  Velocidade       [1;36m{speed:8.2f} MH/s[0m
  CPU do Mac       {pct:8.1f} %        meta 25%
  Chip (máxima)    {temp:>11}
  Tentativas       {total:,}
  Melhor dificuldade   {record}

  Carteira    {address[:10]}…{address[-8:]}
  ────────────────────────────────────────────────────
  {event[-70:]}
  Ctrl+C encerra a mineração  ·  atualização a cada 2 s"""
        print('\033[H\033[2J'+panel)
        with open('.painel.tmp','w') as out: out.write(panel)
        os.replace('.painel.tmp','.painel')

event = 'Aguardando conexão'
def status(*args):
    global event
    event = ' '.join(map(str,args))
    print(event)

def exclusive():
    global guard
    guard = open('.lock','a+')
    try: fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        while True:
            try: fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                try:
                    with open('.painel') as f:
                        print('\033[H\033[2J'+f.read().split('  Ctrl+C')[0]+'  Só visualização · Ctrl+C fecha este painel')
                except FileNotFoundError: pass
                time.sleep(2)
            else: sys.exit('Mineração encerrada.')
    if os.path.exists('.painel'): os.unlink('.painel')

def main():
    global address,current
    # Known Bitcoin genesis block
    h = raw('01000000'+'00'*32+'3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a29ab5f49ffff001d')
    assert scan(h,2083236890,10,D1.to_bytes(32,'little'),c.create_string_buffer(32)) == 3
    address = sys.argv[1] if len(sys.argv)==2 else ''
    if address!='--teste' and not re.fullmatch(r'(bc1[ac-hj-np-z02-9]{11,71}|[13][1-9A-HJ-NP-Za-km-z]{25,34})',address):
        sys.exit('Use ./minerar --teste ou ./minerar ENDEREÇO_PÚBLICO_BTC')
    exclusive()
    print(threads,'threads | meta de 25% da CPU | Ctrl+C para parar')
    for i in range(threads):
        threading.Thread(target=worker,args=(i,),daemon=True).start()
    if address=='--teste':
        print('Bloco gênese verificado. Teste offline de 5 segundos.')
        current = (None,['0','00'*32,'','',[],'01000000','1d00ffff','00000000',True],'',4,bytes(32))
        report(5)
        return
    threading.Thread(target=monitor,daemon=True).start()
    while True:
        try: session()
        except OSError as e:
            current = None
            status(e,'Nova tentativa em 10 s')
            time.sleep(10)

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: print('Encerrado')
