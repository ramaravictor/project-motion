#!/usr/bin/env python3
# Analisis FLSR channel YouTube lewat agen browser-use yang menyambung ke Chrome upload (port 9222, sudah login).
# HANYA MEMBACA: agen dilarang mengubah apa pun di Studio.
# Pakai: ~/browser-use/.venv/bin/python projects/_shared/scripts/bu-flsr.py [out.md]
import os, sys, asyncio
os.environ.setdefault('PYDANTIC_AI_NO_BANNER', '1')
from browser_use import Browser
from browser_use.agent.service import Agent
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.providers.anthropic import AnthropicProvider

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bu-flsr.md'
CH = 'UCj_TPq2_A3dzXlIZVkSt8KA'

TASK = f"""
Kamu analis YouTube. Chrome sudah login ke YouTube Studio channel {CH}.
ATURAN KERAS: HANYA MEMBACA. Jangan klik Simpan, Publikasikan, Hapus, Edit, Upload, jangan ubah visibilitas,
jadwal, judul, setelan, atau balas komentar. Kalau ada dialog yang meminta perubahan, tutup dengan Batal/Esc.

Kumpulkan data untuk framework FLSR (Finding, Listing, Sorting, Recreating):

1. FINDING (ringkasan channel). Buka https://studio.youtube.com/channel/{CH}/analytics/tab-overview/period-default
   Catat untuk 28 hari terakhir: penayangan, waktu tonton, subscriber, dan "Konten teratas".
   Lalu buka tab "Konten" (tab-content) dan filter Shorts jika ada: catat sumber traffic Shorts (Feed Shorts, Penelusuran, dll.)
   dan rasio "Memilih untuk menonton vs menggeser" untuk channel.
   Lalu buka tab "Audiens" (tab-build_audience): catat jam/hari penonton aktif ("Saat penonton Anda ada di YouTube"),
   umur dan gender, serta "Konten yang ditonton audiens Anda" / channel lain yang ditonton audiens (ini kandidat referensi).
   Lalu buka tab "Riset" / "Trends" (tab-research atau tab-inspiration) bila ada: catat topik yang dicari audiens.

2. LISTING (bedah video). Buka https://studio.youtube.com/channel/{CH}/videos/short .
   Untuk 3 Short dengan penayangan tertinggi DAN 3 Short publik dengan penayangan terendah (abaikan yang "Dijadwalkan"),
   buka Analytics tiap video (tab Ringkasan dan Interaksi) dan catat: judul, durasi, penayangan, % "Tetap menonton",
   bentuk grafik retensi (di detik berapa penonton paling banyak turun, apakah ada lonjakan), dan sumber traffic.

3. Kembalikan laporan teks berbahasa Indonesia dengan bagian: FINDING, LISTING (per video), lalu daftar
   "Pola yang terlihat" (maks 6 butir) dan "Topik/format referensi dari luar channel" yang kamu lihat di Audiens/Riset.
   Tulis hanya angka yang benar-benar kamu lihat di layar; kalau tidak ketemu, tulis "tidak terlihat".
"""

async def main():
    prov = AnthropicProvider(api_key=os.environ['ANTHROPIC_AUTH_TOKEN'], base_url=os.environ['ANTHROPIC_BASE_URL'])
    llm = AnthropicModel(os.environ.get('ANTHROPIC_MODEL', 'claude-opus-5-5'), provider=prov, settings={'max_tokens': 8000})
    browser = Browser(cdp_url='http://127.0.0.1:9222', keep_alive=True,
                      allowed_domains=['studio.youtube.com', 'www.youtube.com', 'youtube.com', 'accounts.google.com'])
    agent = Agent(task=TASK, llm=llm, browser=browser, judge=False)
    hist = await agent.run()
    final = None
    for name in ('final_result', 'output'):
        v = getattr(hist, name, None)
        final = v() if callable(v) else v
        if final: break
    final = final or str(hist)
    open(OUT, 'w').write(str(final))
    print('=== LAPORAN AGEN ===\n', final, '\n\ntersimpan:', OUT)

asyncio.run(main())
