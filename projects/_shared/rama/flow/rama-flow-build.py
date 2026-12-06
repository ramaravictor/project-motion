# Rama Flow: lip-sync Wav2Lip per segmen pose dari vo.mp3 project -> frame PNG transparan untuk rama-flow.js.
# Pakai (dari root repo):
#   ~/lipsync/.venv/bin/python projects/_shared/rama/flow/rama-flow-build.py projects/<nama> [--only 0,2]
# Input : projects/<nama>/vo.mp3 dan projects/<nama>/rama-flow.json
#         {"segments": [{"pose": "present", "t0": 0, "t1": 5.2}, {"pose": "point", "t0": 5.2, "t1": 9}, ...]}
#         pose: present | point | thumbs | shocked. t0/t1 = detik di vo.mp3 (pakai batas scene dari envelope.mjs).
# Output: projects/<nama>/rama-flow/<i>/000.png ... (588x416 RGBA, 30 fps sejak t0, sampai t1 + 0,3 dtk)
#         projects/<nama>/rama-flow/manifest.js  (window.RAMA_FLOW_FRAMES)
# Cara kerja: badan = klip Flow (_shared/rama/flow/klip/raw-*.mp4) diputar bolak-balik; Wav2Lip menggambar mulut dari VO;
#   hanya bibir yang ditempel ke frame asli (Poisson + tepi memudar), lalu latar hijau dibuang (flood dari tepi).
# Butuh: ~/lipsync/Wav2Lip (checkpoints/wav2lip.pth, face_detection/detection/sfd/s3fd.pth, sudah ditambal untuk MPS)
#   dan ~/lipsync/.venv (torch mps, opencv, scipy, librosa). Segmen panjang (> 20 dtk) boros RAM; pecah per scene.
import sys, os, json, subprocess, shutil, argparse, numpy as np, cv2
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
KLIP = os.path.join(HERE, "klip")
W2L = os.path.expanduser("~/lipsync/Wav2Lip")
POSE = {"present": ("surprise", 1, 24), "point": ("talks", 116, 168),
        "thumbs": ("smiling", 92, 186), "shocked": ("surprise", 92, 150)}   # rentang frame klip (24 fps, mulai 1)
FPS, EXT, W, H = 30, 0.3, 1280, 712          # klip 1280x720, 4 baris hitam atas/bawah dibuang
CROP = (170, 20, 980, 692)                    # x, y, w, h -> diperkecil 0,6 -> 588x416
OW, OH = 588, 416
MX, MY, AX, AY = 279, 164, 58, 36             # pusat mulut (ruang 588x416) dan setengah sumbu elips bibir (px penuh)
EY = (slice(60, 132), slice(210, 354))        # rambut + kacamata untuk menyejajarkan wajah

ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--only", default="")
ap.add_argument("--no-gfpgan", action="store_true", help="lewati penajaman wajah GFPGAN (lebih cepat, bibir lebih buram)")
A = ap.parse_args()
PROJ = os.path.abspath(A.project); OUT = os.path.join(PROJ, "rama-flow"); TMP = os.path.join(OUT, "_tmp")
segs = json.load(open(os.path.join(PROJ, "rama-flow.json")))["segments"]
only = {int(x) for x in A.only.split(",") if x != ""}
for s in segs: assert s["pose"] in POSE, f"pose tidak dikenal: {s['pose']}"

_cache = {}
def clip(name):
    if name not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{KLIP}/raw-{name}.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                             capture_output=True, check=True).stdout
        _cache[name] = np.frombuffer(raw, np.uint8).reshape(-1, 720, W, 3)[:, 4:716]
    return _cache[name]
def dec(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
def ping(t, n):
    m = int(np.floor(t * 24 + 1e-9)) % (2 * n - 2); return m if m < n else 2 * n - 2 - m
def small_gray(f):
    x, y, w, h = CROP
    return cv2.resize(f[y:y + h, x:x + w], (OW, OH), interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)
ref = small_gray(clip("surprise")[0])[EY]; ref = ref - ref.mean()
WIN = np.outer(np.hanning(ref.shape[0]), np.hanning(ref.shape[1])); FR = np.fft.fft2(ref * WIN)
def offset(f):
    g = small_gray(f)[EY]; g = g - g.mean(); R = np.fft.fft2(g * WIN) * np.conj(FR); R /= np.abs(R) + 1e-6
    c = np.real(np.fft.ifft2(R)); dy, dx = np.unravel_index(np.argmax(c), c.shape); h, w = c.shape
    return (dx if dx < w // 2 else dx - w), (dy if dy < h // 2 else dy - h)
def key(bgr):
    px = bgr.astype(np.float32) / 255; b, g, r = px[..., 0], px[..., 1], px[..., 2]
    cand = (g > 0.38) & (g - np.maximum(r, b) > 0.20)
    lab, _ = nd.label(cand); e = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); e = e[e > 0]
    a = np.clip(nd.uniform_filter((~np.isin(lab, e)).astype(np.float32), 3) * 1.4 - 0.2, 0, 1)
    soft = (a > 0) & (a < 1); g = np.where(soft, np.minimum(g, np.maximum(r, b)), g)
    return (np.dstack([b, g, r, a]) * 255 + 0.5).astype(np.uint8)

os.makedirs(TMP, exist_ok=True)
yy, xx = np.mgrid[0:H, 0:W]
# GFPGAN: pulihkan detail wajah hasil Wav2Lip (96x96) sebelum bibirnya ditempel. Model: ~/lipsync/models/GFPGANv1.4.pth
GFP = None
if not A.no_gfpgan:
    import torch
    from gfpgan import GFPGANer
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    os.chdir(os.path.expanduser("~/lipsync"))  # facexlib menyimpan/membaca model di ./gfpgan/weights (jangan di repo)
    GFP = GFPGANer(model_path=os.path.expanduser("~/lipsync/models/GFPGANv1.4.pth"), upscale=1, arch="clean",
                   channel_multiplier=2, bg_upsampler=None, device=dev)
FB = 448                                       # kotak wajah yang dipertajam (px penuh)
def restore(img, cx, cy):
    if GFP is None: return cv2.addWeighted(img, 1.6, cv2.GaussianBlur(img, (0, 0), 1.6), -0.6, 0)
    x0 = int(np.clip(cx - FB / 2, 0, W - FB)); y0 = int(np.clip(cy - 80 - FB / 2, 0, H - FB))
    box = np.ascontiguousarray(img[y0:y0 + FB, x0:x0 + FB])
    _, faces, out = GFP.enhance(box, has_aligned=False, only_center_face=True, paste_back=True)
    res = img.copy()
    if out is not None and len(faces): res[y0:y0 + FB, x0:x0 + FB] = out
    return res
for i, s in enumerate(segs):
    if only and i not in only: continue
    cname, a0, a1 = POSE[s["pose"]]; fr = clip(cname)[a0 - 1:a1]; n = len(fr)
    offs = [offset(f) for f in fr]
    dur = s["t1"] - s["t0"] + EXT; N = int(round(dur * FPS)); idx = [ping(s["t0"] + k / FPS, n) for k in range(N + 20)]
    inp, wav, res = f"{TMP}/in.mp4", f"{TMP}/a.wav", f"{W2L}/temp/result.avi"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", inp], stdin=subprocess.PIPE)
    for j in idx: p.stdin.write(fr[j].tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["t0"]), "-i", os.path.join(PROJ, "vo.mp3"), "-af", "apad",
                    "-t", str(dur + 0.6), "-ar", "16000", "-ac", "1", wav], check=True)
    r = subprocess.run([sys.executable, "inference.py", "--checkpoint_path", "checkpoints/wav2lip.pth", "--face", inp, "--audio", wav,
                        "--outfile", f"{TMP}/out.mp4", "--face_det_batch_size", "4", "--wav2lip_batch_size", "32"], cwd=W2L, capture_output=True, text=True)
    if r.returncode: sys.exit(f"Wav2Lip gagal di segmen {i}:\n{r.stderr[-1500:]}")
    ls = dec(res); assert len(ls) >= N, (i, len(ls), N)
    od = os.path.join(OUT, str(i)); shutil.rmtree(od, ignore_errors=True); os.makedirs(od); dbg = []
    for k in range(N):
        j = idx[k]; ox, oy = offs[j]; cx = (MX + ox) / 0.6 + CROP[0]; cy = (MY + oy) / 0.6 + CROP[1]
        src = restore(ls[k], cx, cy)
        m8 = ((((xx - cx) / (AX + 10)) ** 2 + ((yy - cy) / (AY + 10)) ** 2) <= 1).astype(np.uint8) * 255
        x0, y0, bw, bh = cv2.boundingRect(m8)
        clone = cv2.seamlessClone(src, fr[j], m8, (x0 + bw // 2, y0 + bh // 2), cv2.NORMAL_CLONE)
        m = np.clip((1.25 - np.sqrt(((xx - cx) / AX) ** 2 + ((yy - cy) / AY) ** 2)) / 0.45, 0, 1)[..., None]
        comp = (fr[j] * (1 - m) + clone * m + 0.5).astype(np.uint8)
        x, y, w, h = CROP
        cv2.imwrite(f"{od}/{k:03d}.png", cv2.resize(key(comp)[y:y + h, x:x + w], (OW, OH), interpolation=cv2.INTER_AREA))
        if k in (N // 5, N // 2, 4 * N // 5): dbg.append(np.hstack([c[int(cy) - 110:int(cy) + 110, int(cx) - 130:int(cx) + 130] for c in (fr[j], ls[k], comp)]))
    cv2.imwrite(f"/tmp/rama-flow-cek-{i}.jpg", np.vstack(dbg))
    print(f"segmen {i} {s['pose']} {s['t0']}-{s['t1']} dtk: {N} frame -> {od}  (cek wajah: /tmp/rama-flow-cek-{i}.jpg)", flush=True)

shutil.rmtree(TMP, ignore_errors=True)
for f in ("result.avi", "temp.wav"):
    if os.path.exists(f"{W2L}/temp/{f}"): os.remove(f"{W2L}/temp/{f}")
man = {"fps": FPS, "w": OW, "h": OH, "segments": []}
for i, s in enumerate(segs):
    d = os.path.join(OUT, str(i)); nfr = len([x for x in os.listdir(d) if x.endswith(".png")]) if os.path.isdir(d) else 0
    if nfr == 0: print(f"PERINGATAN: segmen {i} belum punya frame")
    man["segments"].append({"pose": s["pose"], "t0": s["t0"], "t1": s["t1"], "n": nfr})
open(os.path.join(OUT, "manifest.js"), "w").write("window.RAMA_FLOW_FRAMES = " + json.dumps(man) + ";\n")
print("manifest:", os.path.join(OUT, "manifest.js"))
