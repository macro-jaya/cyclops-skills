# cyclops-skills

Kumpulan skill untuk agen AI yang membantu pekerjaan Cyclops.

## Cara Pemasangan

1. Buka agen AI.
2. Salin dan kirimkan pesan berikut:

> Mohon pasang skill berikut:
> https://raw.githubusercontent.com/macro-jaya/cyclops-skills/main/skills/cyclops-upload-check/SKILL.md

3. Apabila agen meminta konfirmasi, jawab ya.
4. Selesai.

## Cara Pemakaian

Setelah terpasang, panggil skill dengan mengetik garis miring (/) diikuti nama skill dan detailnya, contoh:

/cyclops-retry-job campaign 34288, priority 2, tanggal job 30 Desember 2026, reason post url not found

## Daftar Skill

Ganti tautan pada pesan di atas dengan salah satu tautan berikut, sesuai kebutuhan Anda:

- Pemeriksaan upload job Error
  https://raw.githubusercontent.com/macro-jaya/cyclops-skills/main/skills/cyclops-upload-check/SKILL.md
  Contoh chat ke agen AI: "/cyclops-upload-check cek upload campaign 34288"

- Retry job Error (per job dengan priority)
  https://raw.githubusercontent.com/macro-jaya/cyclops-skills/main/skills/cyclops-retry-job/SKILL.md
  Contoh chat ke agen AI: "/cyclops-retry-job campaign 34288, priority 2, tanggal job 30 Desember 2026, reason post url not found"

- Report harian job
  https://raw.githubusercontent.com/macro-jaya/cyclops-skills/main/skills/cyclops-daily-report/SKILL.md
  Contoh chat ke agen AI: "/cyclops-daily-report 29 Desember 2026"

- Report gambar (chart monitoring)
  https://raw.githubusercontent.com/macro-jaya/cyclops-skills/main/skills/cyclops-image-report/SKILL.md
  Contoh chat ke agen AI: "/cyclops-image-report report gambar 30 Desember 2026"

## Catatan

- Skill ini memerlukan agen AI yang sudah terhubung dengan Cyclops. Jika belum, agen akan memberitahukan Anda.
- Anda tidak perlu memahami isi berkas pada repositori ini; agen akan membacanya sendiri.
