# Tanam jumlah frame (NF) dan label 3D (PINS) dari seq/<id>/pins.json ke index.html.  python3 build.py
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); NF, PI, NL = {}, {}, {}
for sid in sorted(os.listdir(os.path.join(H, 'seq'))):
    p = os.path.join(H, 'seq', sid, 'pins.json')
    if not os.path.exists(p): continue
    d = json.load(open(p)); NF[sid] = d['n']
    if max(d.get('lit', [-1])) >= 0: NL[sid] = d['lit']
    PI[sid] = [[dict(k=q['k'], name=q.get('name'), year=q.get('year'), xy=q['xy']) for q in fr] for fr in d['pins']]
s = open(os.path.join(H, 'index.html')).read()
s = re.sub(r'/\*NF\*/.*?/\*NF\*/', '/*NF*/' + json.dumps(NF, separators=(',', ':')) + '/*NF*/', s, flags=re.S)
s = re.sub(r'/\*PINS\*/.*?/\*PINS\*/', '/*PINS*/' + json.dumps(PI, separators=(',', ':')) + '/*PINS*/', s, flags=re.S)
s = re.sub(r'/\*NL\*/.*?/\*NL\*/', '/*NL*/' + json.dumps(NL, separators=(',', ':')) + '/*NL*/', s, flags=re.S)
open(os.path.join(H, 'index.html'), 'w').write(s); print('NF', NF)
