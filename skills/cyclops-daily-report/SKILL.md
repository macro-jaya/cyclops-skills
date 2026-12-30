---
name: cyclops-daily-report
description: Use when generating Cyclops daily job reports by date.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cyclops, daily-report, monitoring, mcp]
    related_skills: [cyclops-campaign-triage, cyclops-upload-check, cyclops-retry-job]
---

# Cyclops Daily Report (Job Pejaten)

## When to Use

Use when the user asks for "report daily", "daily report", "report job pejaten", laporan harian per tanggal, atau beberapa tanggal. Uses `cyclops-be-mcp` monitoring tools.

## Step 1 — Ambil angka monitoring

- Untuk setiap kategori (**Campaign**, **Booster**, **Mass Report**) dan setiap platform (**twitter, instagram, youtube, facebook, tiktok**), panggil tool monitoring yang sesuai:
  - Campaign → `list_campaign_monitoring`
  - Booster → `list_booster_monitoring`
  - Mass Report → `list_mass_report_monitoring`
- Satu query per platform per kategori. Parameter: `platform=[platform]`, `date_start=YYYY-MM-DD`, `date_finish=YYYY-MM-DD`.
- Satu tanggal = satu snapshot yang sama untuk semua kategori/platform; jangan tarik tanggal berbeda di tengah report.
- Ambil angka dari `graph_status`: **OK**, **Error**, **In Queue**, **In Progress**. **Canceled** dan **Expired** tidak dipakai.
- **Jangan hitung dari baris executed-jobs mentah** — report daily pakai `graph_status`.

## Step 2 — Hitung persentase

- Penyebut = `OK + Error + In Queue + In Progress` (Canceled & Expired tidak dihitung).
- `persen = OK / penyebut × 100`, 1 angka desimal, pembulatan half-up (setara `toFixed(1)`). Gunakan Python `Decimal` dengan `ROUND_HALF_UP`, jangan hitung mental.
- Penyebut 0 → platform **tidak dicetak**.
- OK 0 dengan penyebut > 0 → tetap dicetak `0.0%`.

## Step 3 — Format bubble (polos, tanpa bold/code)

Header persis:

`Report Job Pejaten <d> <Bulan> <Tahun>`

- `<d>` hari tanpa nol depan; `<Bulan>` bahasa Indonesia: Januari, Februari, Maret, April, Mei, Juni, Juli, Agustus, September, Oktober, November, Desember.
- Tanpa baris tambahan di bawah header.
- Urutan kategori: **Campaign → Booster → Mass Report**, dipisah **satu baris kosong**.
- Di bawah tiap kategori (`Campaign`, `Booster`, `Mass Report`), urutan platform: **Twitter, Instagram, Youtube, Facebook, Tiktok**.
- Format baris: `Twitter: 70.2%` — titik dua + spasi, desimal titik, 1 angka.
- Kategori tanpa job → `– Tidak ada data –`.
- Tanpa TOTAL, tanpa catatan/basis/jam di dalam bubble report.

Contoh:

```text
Report Job Pejaten 29 Desember 2026

Campaign
Twitter: 70.2%
Instagram: 87.4%
Youtube: 80.0%
Facebook: 81.6%
Tiktok: 80.4%

Booster
– Tidak ada data –

Mass Report
– Tidak ada data –
```

## Aturan tanggal & mode

- Perintah `report daily <tanggal>` → hanya tanggal itu.
- Tanpa tanggal → tanggal **hari ini (WIB)**.
- Beberapa tanggal → **satu bubble per tanggal**.
- Report tanggal hari ini masih parsial; sebut jam snapshot di bubble catatan, bukan di bubble report.
- Kalau user minta **"dengan note"**: setelah blok terakhir, satu baris kosong lalu `Note:` diikuti baris `- ...` (bubble report tetap polos; catatan/basis/jam di bubble terpisah).
- "Persentase proyeksi / tanpa inqueue" adalah basis lain `OK / (OK + Error)` — **jangan dipakai** untuk report daily.
- Kalau user minta rekap Error → ketemu/tidak → di-OK-in per tanggal, itu alur **`cyclops-upload-check`**, bukan skill ini.
