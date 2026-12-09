# Cocokkan kata script VO (paragraf = scene) dengan timestamp kata whisper-cli (-ml 1 -sow -ojf).
# Pakai: python3 align-whisper.py <whisper.json> <vo-script.txt> <out.json>
# Hasil: [{words, st (detik mulai tiap kata), end}] per paragraf. Kata yang tidak cocok diinterpolasi.
import json, re, difflib, sys
WJ, SCRIPT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
d = json.load(open(WJ))['transcription']
W = [(norm(x['text']), x['offsets']['from'] / 1000, x['offsets']['to'] / 1000) for x in d if norm(x['text'])]
paras = [p.strip() for p in re.split(r'\n\s*\n', '\n'.join(l for l in open(SCRIPT).read().split('\n') if not l.startswith('#'))) if p.strip()]
S = []; [S.extend((i, norm(w)) for w in p.split() if norm(w)) for i, p in enumerate(paras)]
sm = difflib.SequenceMatcher(None, [s[1] for s in S], [w[0] for w in W], autojunk=False)
st = [None] * len(S); en = [None] * len(S)
for a, b, n in sm.get_matching_blocks():
    for k in range(n): st[a + k], en[a + k] = W[b + k][1], W[b + k][2]
known = [k for k in range(len(S)) if st[k] is not None]
for k in range(len(S)):                      # interpolasi kata yang tidak cocok
    if st[k] is None:
        lo = max([j for j in known if j < k], default=None); hi = min([j for j in known if j > k], default=None)
        a_ = en[lo] if lo is not None else 0; b_ = st[hi] if hi is not None else a_ + .4
        nlo = lo if lo is not None else -1; nhi = hi if hi is not None else len(S)
        st[k] = a_ + (b_ - a_) * (k - nlo) / (nhi - nlo) - .05; en[k] = st[k] + .25
print('cocok', len(known), '/', len(S), file=sys.stderr)
out = []
for i in range(len(paras)):
    ks = [k for k in range(len(S)) if S[k][0] == i]
    out.append({'words': [S[k][1] for k in ks], 'st': [round(st[k], 3) for k in ks], 'end': round(en[ks[-1]], 3)})
json.dump(out, open(OUT, 'w'))
for i, o in enumerate(out): print(i + 1, o['st'][0], o['end'], len(o['words']), file=sys.stderr)
