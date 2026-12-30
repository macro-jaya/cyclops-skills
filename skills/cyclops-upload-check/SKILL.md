---
name: cyclops-upload-check
description: Use when checking Cyclops Error job uploads and post URLs.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cyclops, posturl, upload-check, mcp]
    related_skills: [cyclops-campaign-triage]
---

# Cyclops Upload Check (Job Error → Post URL)

## When to Use

Use when the user asks to pull Cyclops jobs with status `Error` and verify whether the post actually went up on the account profile, or asks to fill in the post URL afterward. Triggers in Indonesian: "cek upload", "cek upload saja", "cek upload terus post url", "isi posturl job error". Uses `cyclops-be-mcp`, `cyclops-mongo-mcp`, and browser tools.

## Mode Rules (baca dulu sebelum eksekusi)

- **"Cek upload" / "cek upload saja"** = READ-ONLY. Pull jobs, verify uploads in browser, report result + URL, then ask permission before any update. Never call `set_job_post_url` in that turn.
- **"Cek upload terus post url"** (or equivalent explicit permission) = check upload first, then update in the same turn, only for jobs confirmed found.
- Urutan wajib: **cek upload dulu → baru isi posturl**.
- User dan laporan berbahasa Indonesia.

## Stop Condition (captcha / login wall / bot block)

- Kalau di tengah batch muncul **captcha**, halaman minta **login**, atau bot wall yang menghalangi pengecekan: **STOP** pengecekan saat itu juga. Jangan coba solve captcha, jangan login, jangan lanjut ke akun berikutnya, jangan ulang-ulang refresh untuk menembus blokir.
- **Hentikan proses scan platform itu saat itu juga** (terminate/kill worker atau loop scan untuk platform tersebut; jangan biarkan proses lanjut di background). Catat akun ke berapa yang kena dan **server desktop yang dipakai** (mis. TikTok → `desktop-205`, Twitter → `desktop-200`).
- **Kirim notifikasi stop ke user SEGERA saat itu juga** — jangan menunggu platform/worker lain selesai. Kalau platform lain masih berjalan, biarkan lanjut di background dan kirim laporan akhirnya terpisah; user tidak boleh dibuat menunggu semua platform hanya untuk tahu satu platform kena captcha/login. Kalau UI/runner tidak mendukung partial message, jalankan tiap platform sebagai job terpisah (atau kirim progress per platform).
- Laporkan ke user saat itu juga (jangan menunggu batch selesai): total target, jumlah yang sudah dicek, sisa yang belum dicek, hasil sementara (ketemu / tidak ketemu / gagal), **platform + server desktop tempat gagal** (contoh: "TikTok gagal di desktop-205"), akun yang memicu, dan alasan stop (captcha/login). Contoh: "117 TikTok — 1 dicek gagal captcha di desktop-205 (akun dilah_shafa), 116 belum dicek; proses TikTok dihentikan."
- Akun yang kena captcha/login dicatat sebagai **pengecekan gagal**; akun yang belum sempat dicek dicatat sebagai **belum dicek** (jangan dianggap tidak ketemu).
- Kalau mode update sudah diizinkan, job yang sudah terkonfirmasi ketemu sebelum stop boleh diupdate; job yang belum dicek atau gagal dicek dibiarkan `Error`. Setelah report, tunggu instruksi user untuk lanjut.

## Step 1 — Ambil job Error

- **Default reason error** kalau user tidak menyebut reason lain: **PostUrl not found, trouble signal, slow internet, low internet, connection trouble, bad signal, Service restarted/stopped**.
- Cocokkan reason **case-insensitive saja** (hanya normalisasi capitalize); **susunan huruf/ejaan harus sama** — jangan ganti sinonim atau memetakan `trouble signal` / `bad signal` ke reason lain seperti `low signal`, `no signal`, atau `signal not found`. Jangan hanya filter `PostUrl not found` kalau user minta default set di atas.
- **Scope default: CAMPAIGN saja.** Jangan ikut booster/mass report kecuali user secara eksplisit menyebut booster/mass report.
- Pull jobs by date + platform via MCP, filter `status.status == "Error"`.
- For a known campaign: `list_campaign_executed_jobs(id=..., error_reason=<reason>, per_page=100)` untuk **setiap reason** yang cocok; paginate while `paginate.pages > paginate.page`. For cross-campaign/date+platform pulls: `mongo_find` read-only on `jobs` + `jobstatus` (join by jobid).
- Job `Error` selalu punya `status.detail.posturl` kosong → upload **wajib** dicek manual.
- Field penting: `_id` (job id), `channel.name` (akun), `detail.text` (caption), `detail.other` (judul/varian), `detail.profile_url` (link profil), `status.detail.error`, `status.detail.exec_time`.
- **Jangan dump baris mentah** — record memuat kredensial (email, otp_key, dll). Tampilkan hanya field aman yang dibutuhkan.

## Step 2 — Cek upload (read-only)

- Buka `detail.profile_url` di browser. Tersedia 5 MCP desktop dengan mapping **TETAP** (jangan diacak/ditukar): **Twitter → desktop-200, Instagram → desktop-204, TikTok → desktop-205, Facebook → desktop-136, YouTube → desktop-137**. **Satu platform satu server** — jangan pakai server yang sama untuk dua platform berbeda. Beri **jeda 5 detik antar akun**.
- **X/Twitter**: buka profil via browser, baca daftar post terbaru dan link `/status/`; cocokkan caption. Berhasil tanpa login.
- **Facebook**: timeline profil tanpa login sering tidak tampil (muncul "Log in"). Workaround: buka profil, ambil link `photo/?fbid=...&set=pb.` dari grid foto, fetch/cek halaman foto tersebut untuk mencari caption `detail.text`. Kalau cocok, buka halaman foto dan ambil link anchor `/posts/` sebagai post URL. Jangan update kalau hanya ketemu foto tanpa URL post.
- **TikTok**: halaman profil bisa menampilkan "Something went wrong"; klik tombol **Refresh** dan tunggu ~10 detik. Kalau setelah Refresh muncul **captcha** (mis. "Drag the slider to fit the puzzle"), **STOP** sesuai Stop Condition — jangan coba solve/wait captcha, laporkan dan hentikan batch. Daftar post ada di link `/video/` **dan** `/photo/` — untuk `post-media` gambar, post TikTok biasanya berupa `/photo/<id>`, bukan `/video/<id>`. Buka halaman `/photo/` atau `/video/` untuk membaca caption dan cocokkan; jangan hanya fetch HTML halaman `/photo/` karena datanya di-render client-side.
- **YouTube**: judul = `detail.other`, deskripsi = `detail.text`; cek tab **Videos + Shorts**.
- **Kalau ada 2 atau lebih kandidat video/post yang cocok** (caption/judul/deskripsi sama): ambil kandidat **paling baru / terakhir** (mis. upload date paling baru, atau ID/URL paling baru), lalu pakai URL itu untuk update.
- Klasifikasikan hasil: **ketemu** (+ URL post), **tidak ketemu**, atau **pengecekan gagal** (halaman nggak kebuka).
- "Tidak ketemu" = tidak kelihatan di cek publik, **bukan** bukti belum upload. Jangan disimpulkan sebagai belum posting.
- Kalau ketemu tapi tanpa URL (sering di X) → jangan diupdate, biarkan Error dan laporkan.

## Step 3 — Update hanya yang ketemu

- Sebelum update, baca data fresh dulu. **Skip** job yang sudah `OK`, `In Queue`, atau `In Progress`.
- Update hanya job yang ketemu: set status `OK`, `status.detail.posturl` = URL post, kosongkan error, pertahankan `exec_time` asli (0 boleh).
- Tool: `set_job_post_url(job_id, status="OK", post_url=...)` (status wajib). Di test campaign 34288, tool ini mengubah status jadi `OK` dan mengisi `detail.posturl`, mempertahankan `exec_time`, tetapi **tidak mengosongkan `detail.error`** (tetap tersimpan `PostUrl not found`). Setelah update, read back dan laporkan kondisi aktual; jangan klaim error kosong kalau masih ada.
- Tidak ketemu atau pengecekan gagal → biarkan `Error`.
- Mutasi status adalah aksi eksternal: saat mode read-only, minta izin dulu dan sebutkan jumlah job yang akan diubah.

## Pitfalls

- Jangan pernah menganggap caption cocok hanya dari terjemahan otomatis; selalu lihat teks asli.
- Jangan pakai kesamaan username saja; cocokkan caption/judul.
- Kalau ada beberapa kandidat cocok, pilih yang paling baru/terakhir — jangan biarkan ambigu tanpa aturan; untuk YouTube bandingkan upload date atau urutan terbaru.
- Status job di view bisa jadi attempt terakhir saja; kalau perlu riwayat attempt, cek `jobstatus` by `jobid`.
- Jangan pernah menulis langsung ke Mongo; `cyclops-mongo-mcp` read-only. Semua update lewat MCP resmi.
- Jangan tampilkan email, otp_key, atau field kredensial lain di laporan.

## Report Shape

1. Total job Error yang dicek per tanggal/platform, plus **server desktop yang dipakai per platform** (dari mapping tetap).
2. Ringkasan: ketemu / tidak ketemu / pengecekan gagal / belum dicek (kalau stop di tengah batch).
3. Tabel aman: job id, platform, channel, username, hasil, URL post (jika ada). Sertakan daftar/file terpisah untuk semua job yang sudah ketemu post_url (job_id, platform, username, post_url, status update).
4. Kalau boleh update: jumlah yang diupdate + verifikasi read-back. Kalau mode read-only: minta izin sebelum update.
5. Kalau kena stop condition: sebutkan total target, jumlah sudah dicek, sisa belum dicek, **platform + server desktop yang gagal**, akun pemicu, dan alasan stop (captcha/login); sebutkan juga bahwa proses scan platform itu sudah dihentikan.
