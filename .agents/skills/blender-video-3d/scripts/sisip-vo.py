# Sisipkan paragraf VO baru ke vo.mp3 yang sudah ada, tanpa generate ulang semua paragraf (suara lama tetap sama).
# Pakai: python3 sisip-vo.py <vo-lama.mp3> <out.mp3> <detik>:<baru.wav> [<detik>:<baru.wav> ...]
#   <detik>   = titik tengah jeda antar-paragraf di VO LAMA (ambil dari BND lama), tempat paragraf baru masuk.
#   <baru.wav> = hasil omnivoice-clone.py untuk paragraf baru saja (script sementara berisi satu paragraf).
# Hening di awal/akhir paragraf baru dipotong, lalu diberi jeda 0,3 dtk di kedua sisi (total ±0,6 dtk = --gap 0.6).
# Keluaran: daftar geser. BND baru = semua batas lama >= detik digeser +panjang, plus batas baru di detik+panjang.
import array, subprocess, sys

SR, PAD = 44100, 0.3

def pcm(f):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    a = array.array('h'); a.frombytes(out); return a

def trim(a, thr=500, margin=.03):
    i = next((k for k in range(len(a)) if abs(a[k]) > thr), 0)
    j = next((k for k in range(len(a) - 1, -1, -1) if abs(a[k]) > thr), len(a) - 1)
    m = int(margin * SR); return a[max(0, i - m):j + m]

if len(sys.argv) < 4:
    sys.exit(__doc__ or 'pakai: sisip-vo.py <vo-lama.mp3> <out.mp3> <detik>:<baru.wav> ...')
old, out = pcm(sys.argv[1]), sys.argv[2]
ins = sorted((float(x.split(':', 1)[0]), x.split(':', 1)[1]) for x in sys.argv[3:])
pad = array.array('h', [0] * int(PAD * SR))
res, last, geser = array.array('h'), 0, 0.0
for t, f in ins:
    cut = int(t * SR); seg = pad + trim(pcm(f)) + pad
    res += old[last:cut] + seg; last = cut
    L = len(seg) / SR
    print(f'sisip di {t:.2f} dtk lama (= {t + geser:.2f} dtk baru): +{L:.3f} dtk  [{f}]')
    geser += L
res += old[last:]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', out],
               input=res.tobytes(), check=True)
print(f'total {len(res) / SR:.3f} dtk (lama {len(old) / SR:.3f}) -> {out}')
