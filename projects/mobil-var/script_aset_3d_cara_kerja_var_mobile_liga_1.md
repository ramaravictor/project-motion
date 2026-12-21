# Script & Panduan Aset 3D: Cara Kerja VAR Mobile di Liga 1 Indonesia

**Format:** Short-Form Video (Reels / TikTok / YouTube Shorts)  
**Target Durasi:** 55–60 Detik  
**Gaya Visual:** Animasi 3D (*Cutaway / X-Ray*, *Data Flow*, dan *Camera Tracking*)

---

## 1. Script Video 3D

Dirancang dengan teknik **pattern interrupt** di 3 detik pertama, **curiosity gap** di awal, dan visual *x-ray* di tengah untuk menjaga retensi penonton hingga akhir video.

| Waktu | Visual 3D & Pergerakan Kamera | Voiceover (VO) |
| :--- | :--- | :--- |
| **0:00–0:04**<br>*(Hook)* | *Close-up* wasit 3D membuat gestur kotak TV. Kamera langsung *zoom-out* cepat menembus tribun, keluar stadion, berhenti tepat di depan truk boks putih bertuliskan **VAR MOBILE** di area parkiran. | "Saat wasit Liga 1 bikin gestur ini... keputusan golnya sebenarnya bukan datang dari dalam stadion, tapi dari dalam truk boks di parkiran." |
| **0:04–0:13**<br>*(Curiosity Gap)* | *Split-screen* 3D singkat: ruang VAR permanen Eropa yang mewah vs. peta Indonesia dengan beberapa truk VAR Mobile meluncur antar-stadion. | "Beda sama liga Eropa yang punya ruang VAR permanen, stadion di Indonesia punya infrastruktur yang beda-beda. Makanya, Liga 1 pakai **VAR Mobile**." |
| **0:13–0:26**<br>*(X-Ray / Cutaway)* | Efek *x-ray* menembus bodi samping truk. Terlihat tata letak interior: 3 kursi (VAR, AVAR, Replay Operator), **6 layar monitor**, rak server di belakang, **3 unit AC** dengan partikel udara dingin biru, dan generator di kompartemen bawah. | "Kalau dinding truk ini kita bedah, isinya mirip markas rahasia. Ada tiga orang di depan enam monitor, lengkap sama server dan generator sendiri. Bahkan ada tiga AC sekaligus—dua di antaranya khusus mendinginkan server biar nggak *overheat*." |
| **0:26–0:42**<br>*(Alur Data)* | Kamera balik ke lapangan. Garis cahaya neon melesat dari **11–13 titik kamera** (termasuk kamera mini di gawang), mengalir lewat kabel ke server truk. Animasi *slow-motion* muncul di monitor Replay Operator. | "Begini cara kerjanya: sinyal dari belasan kamera stadion—termasuk kamera mini di gawang—langsung ditarik ke server di dalam truk. Setiap ada gol atau pelanggaran keras, mereka langsung melakukan *silent check* tanpa kamu sadar." |
| **0:42–0:53**<br>*(Klimaks)* | Wasit VAR 3D menekan tombol komunikasi (*push-to-talk*). Gelombang sinyal melesat dari atap truk ke *earpiece* wasit utama, lalu menyala di layar monitor pinggir lapangan (*On-Field Review*). | "Kalau ada kejanggalan, wasit VAR tekan tombol komunikasi ke telinga wasit utama. Sinyal tayangan ulang langsung dikirim balik ke layar pinggir lapangan untuk *On-Field Review*." |
| **0:53–0:58**<br>*(Payoff / Loop)* | Wasit utama 3D menunjuk titik penalti. Kamera *pull-back* kembali ke truk VAR Mobile di parkiran. | "Jadi lain kali laga berhenti lama, ingat: nasib tim kamu sebenarnya lagi ditentukan dari parkiran stadion." |

---

## 2. Referensi Gambar & Daftar Aset 3D

Gunakan dua referensi foto berikut untuk menjaga akurasi proporsi, *texturing*, dan *blocking* saat membuat model 3D (misalnya di Blender, Cinema 4D, atau Unreal Engine).

### A. Eksterior Truk VAR Mobile
<Image alt="Eksterior truk boks putih VAR Mobile PT Liga Indonesia Baru dengan ventilasi dan tangga lipat" caption="Referensi eksterior truk VAR Mobile Liga 1" src="image_agent_tag_13407722993622759963"/>

* **Detail Pemodelan:**
  * Boks putih besar berbasis truk sedang.
  * Tangga lipat besi di pintu samping.
  * Kisi-kisi ventilasi besar di sisi belakang untuk ruang server dan generator.
  * Tipografi **VAR MOBILE – PT. LIGA INDONESIA BARU** di sisi bodi truk.

### B. Layar Monitor *On-Field Review* (OFR)
<Image alt="Monitor On-Field Review VAR berdiri di pinggir lapangan stadion Indonesia" caption="Referensi tiang dan layar monitor OFR" src="image_agent_tag_13407722993622758936"/>

* **Detail Pemodelan:**
  * Tiang penyangga hitam yang meruncing ke atas.
  * Tudung pelindung cahaya (*sun hood*) di sekeliling layar monitor agar tetap jelas di bawah lampu stadion.
  * Jalur kabel sinyal yang mengarah ke pinggir lapangan.

### C. Checklist Aset 3D Tambahan
- [ ] **Interior Truk (VOR):** 6 unit layar monitor berjajar, 3 kursi operator (VAR, AVAR, Replay Operator), meja konsol, dan tombol *push-to-talk*.
- [ ] **Ruang Teknis Belakang:** Rak server dengan lampu LED berkedip, 3 unit AC (1 di ruang kerja, 2 di ruang server), dan kompartemen generator daya.
- [ ] **Stadion & Kamera:** 11–13 titik kamera di sekeliling stadion (kamera utama tribun, kamera garis *offside*, dan 2 kamera mini/GoPro di area gawang).
- [ ] **Efek Visual (VFX):** Garis cahaya neon (*data flow*) untuk transmisi sinyal, partikel udara dingin biru dari AC, serta *shader x-ray* untuk transisi menembus dinding truk.

---

## 3. Daftar Sumber Fakta

Seluruh detail teknis dalam *script* ini mengacu pada implementasi resmi PT Liga Indonesia Baru (LIB) dan protokol VAR FIFA:

1. **Konsep & Jumlah Unit:** PT LIB mulai menerapkan sistem *VAR Mobile* pada babak *Championship Series* Liga 1 2023/2024, dengan total rencana 15 perangkat VAR (3 unit permanen dan 12 unit *VAR Mobile*) untuk mengakomodasi perbedaan infrastruktur stadion di Indonesia.
2. **Spesifikasi Interior Mobil VAR:** Setiap unit *VAR Mobile* dilengkapi **6 layar monitor**, komputer, server, generator daya mandiri, serta **3 unit AC** (1 unit di ruang kerja VAR dan 2 unit khusus di ruang server untuk mencegah *overheat*).
3. **Personel di Dalam Truk:** Ruang *Video Operation Room* (VOR) diisi oleh 3 peran utama:
   * **VAR:** Ofisial utama yang berkomunikasi langsung dengan wasit di lapangan.
   * **AVAR (*Assistant VAR*):** Terus memantau jalannya pertandingan secara langsung saat VAR mengecek insiden.
   * **RO (*Replay Operator*):** Mengoperasikan sudut kamera dan tayangan ulang.
4. **Jumlah Kamera:** Implementasi VAR di stadion Liga 1 menggunakan sekitar **11 hingga 13 titik kamera** yang terhubung ke sistem VAR, termasuk 2 kamera *GoPro*.
5. **Protokol Komunikasi & Review:** VAR otomatis melakukan pemeriksaan diam-diam (*silent check*) untuk 4 insiden utama (gol, penalti, kartu merah langsung, dan salah identitas). Wasit VAR hanya bisa berbicara ke *earpiece* wasit utama saat menekan tombol komunikasi, dan untuk keputusan subjektif, wasit diarahkan mengecek sendiri melalui layar **On-Field Review (OFR)** di pinggir lapangan.