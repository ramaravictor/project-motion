# Rakit data untuk index.html Ep 2:
#   1. seq/pins.js  ← titik proyeksi label dari seq/<shot>/proj.json (hasil ep2.py)
#   2. envelope audio_envelope.json → di-inline ke index.html (/*ENV*/…/*ENV*/)
# Pakai (dari folder ini): python3 build.py
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
pins = {}
for d in sorted(os.listdir(os.path.join(H, 'seq'))):
    p = os.path.join(H, 'seq', d, 'proj.json')
    if os.path.isfile(p):
        j = json.load(open(p))
        if j.get('pins') and len(j['frames']) == j['n']: pins[d] = j['pins']
open(os.path.join(H, 'seq', 'pins.js'), 'w').write('window.PINS = ' + json.dumps(pins, separators=(',', ':')) + ';\n')
env = json.load(open(os.path.join(H, 'audio_envelope.json')))
ix = os.path.join(H, 'index.html'); s = open(ix).read()
s = re.sub(r'/\*ENV\*/.*?/\*ENV\*/', '/*ENV*/' + json.dumps(env, separators=(',', ':')) + '/*ENV*/', s, flags=re.S)
open(ix, 'w').write(s)
print('pins:', ', '.join(f'{k}({len(v)})' for k, v in pins.items()), '· env', len(env))
