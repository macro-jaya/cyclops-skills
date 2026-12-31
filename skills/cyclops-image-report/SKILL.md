---
name: cyclops-image-report
description: Use when generating Cyclops monitoring chart images.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cyclops, monitoring, infographic, donut-chart, mcp]
    related_skills: [cyclops-daily-report]
---

# Cyclops Image Report (Monitoring Chart)

## When to Use

Ketika user minta **"report gambar ... tanggal <tanggal>"** (atau variasi yang menyerupai itu): buat satu laporan gambar gabungan untuk tanggal tersebut berisi chart monitoring **Campaign, Booster, dan Mass Report** sekaligus, urutan Campaign → Booster → Mass Report, ditumpuk vertikal dalam satu PNG.

Tanggal mengikuti permintaan; kalau tidak disebut, pakai tanggal hari ini WIB.

Bisa juga dipakai untuk permintaan chart per kategori saja, misalnya "bikin chart campaign 30 desember".

## Sumber data (MCP Cyclops, read-only)

**Gunakan MCP `cyclops-be-mcp`, JANGAN pakai API/HTTP endpoint.**

| Kategori | MCP tool |
|---|---|
| Campaign | `list_campaign_monitoring` |
| Booster | `list_booster_monitoring` |
| Mass Report | `list_mass_report_monitoring` |

Untuk setiap platform (`twitter`, `facebook`, `tiktok`, `youtube`, `instagram`), panggil tool kategori dengan `platform=[platform]`, `date_start=YYYY-MM-DD`, `date_finish=YYYY-MM-DD`. Satu tanggal = snapshot yang sama untuk semua kategori/platform. Ambil angka dari field `graph_status` di response.

Simpan hasil ke file JSON:
- Per kategori: `{ "twitter": {"OK": ...}, "facebook": {...}, ... }` (nilai boleh langsung `graph_status` atau response utuh yang punya `graph_status`).
- Macro: `{ "Campaign": {...}, "Booster": {...}, "Mass Report": {...} }`.

Urutan & penamaan platform di gambar: **Twitter, Facebook, Tiktok, Youtube, Instagram**.

## Aturan status

- Semua status dihitung, jangan ada pengurangan.
- **In Queue digabung ke In Progress** (satu slice teal).
- 5 segmen, urutan clockwise dari jam 12: Success(OK) → In Progress(In Progress + In Queue) → Failed(Error) → Canceled → Expired.

| Label | Sumber `graph_status` | Warna |
|---|---|---|
| Success | `OK` | `#017EFA` |
| In Progress | `In Progress` + `In Queue` | `#50E3C2` |
| Failed | `Error` | `#E3507A` |
| Canceled | `Canceled` | `#9803FC` |
| Expired | `Expired` | `#3C3D45` |

## Aturan tampilan

- Canvas **1600x475**, background `#191F2D`.
- Judul kiri atas: `Campaign 19 December 2026` / `Booster 30 December 2026` / `Mass Report 30 December 2026` (format `<Kategori> <D> <Bulan Inggris> <Y>`), font Arimo Bold 55, warna `#9DA4B6`, x=60, baseline y=82.
- Label platform di atas tiap donut: Arimo 28, warna `#D3D9E7`, baseline y=148, center di bawahnya.
- Tidak ada legend, angka, persentase, garis, atau dekorasi lain.
- Donut: center y=289.5, outer radius 126, inner radius 61.5, background di lubang, mulai dari jam 12 clockwise.
- Jarak center antar donut 275 px, grup di-center di x=800: `cx = 800 + (i - (n-1)/2) * 275`.
- **Skip platform yang tidak punya job sama sekali** (total semua status = 0): jangan tampilkan label/donut/kosong, langsung renumber/center chart yang tersisa (n = jumlah platform yang ada datanya).
- Jika total hanya sebagian status (mis. Canceled/Expired 0), slice bernilai 0 otomatis tidak digambar.
- Snapshot data live bisa berubah; sebutkan jam snapshot di balasan.

## Generator

- Macro (default untuk trigger utama):

```bash
python3 scripts/make_macro_infographic.py <YYYY-MM-DD> <output.png> <data.json>
```

- Per kategori:

```bash
python3 scripts/make_monitoring_infographic.py <YYYY-MM-DD> "<Judul>" <output.png> <data.json>
```

Contoh:

```bash
python3 scripts/make_monitoring_infographic.py 2026-12-30 "Campaign 30 December 2026" /opt/data/workspace/campaign_30_december_2026.png /opt/data/workspace/campaign_30_december_2026.json
```

Script membaca font Arimo dari `assets/` di dalam folder skill ini.
