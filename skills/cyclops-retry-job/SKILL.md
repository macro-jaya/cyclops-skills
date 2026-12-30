---
name: cyclops-retry-job
description: Use when retrying Cyclops Error jobs by job id.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cyclops, retry, jobs, priority, mcp]
    related_skills: [cyclops-campaign-triage, cyclops-upload-check]
---

# Cyclops Retry Error Job (per job + priority)

## When to Use

Use when the user asks to list all Cyclops Error jobs with their error reasons for a campaign, or to retry failed jobs **per job** with priority 0-4. Triggers: "retry error", "retry per job", "retry campaign <id>", "ambil semua error beserta reason", "test retry 1 job id". Uses `cyclops-be-mcp` and `cyclops-mongo-mcp`.

## Rules

- **Retry adalah mutasi eksternal.** Baca daftar error dulu; eksekusi retry hanya kalau user minta retry/test dengan target jelas. Sebutkan target type, id, tanggal, reason, dan priority yang dipakai sebelum eksekusi.
- **Jangan menebak / mengisi sendiri parameter yang tidak diberikan user.** Sebelum retry, WAJIB ada semua parameter berikut; kalau ada yang kosong, **tanya user dulu dan jangan eksekusi retry**:
  1. **Jenis target**: campaign / booster / mass report
  2. **ID target**: campaign/booster/mass report id
  3. **Tanggal**: tanggal job (start/finish atau rentang tanggal) yang dicek/di-retry
  4. **Error reason**: reason apa saja yang mau di-retry (sebutkan reason kanonik, atau konfirmasi kalau user memang minta semua reason)
  5. **Priority**: angka 0-4
- Jangan menganggap "semua error" = semua reason kalau user belum menyebut reason; tanyakan dulu. Jangan memakai priority campaign/job sebagai default tanpa persetujuan user. Jangan pakai tanggal hari ini secara otomatis.
- **User cukup memberikan id target (campaign/booster/mass report), bukan job id.** Ambil `job_id` dari hasil `list_campaign_executed_jobs` (mis. `_id`) setelah filter error reason/tanggal; lalu retry per job memakai `job_id` tersebut. Jangan minta user menebak/menghafal job id kalau daftar job bisa diambil.
- **Per job, bukan per campaign.** Pakai `retry_campaign_job(id=<campaign_id>, job_id=<job _id>, priority=<0-4>)`; `id` di sini adalah id campaign/booster/mass report, `job_id` adalah `_id` job dari job list. Jangan pakai `retry_campaign_failed_jobs` / `retry_campaign_queue_jobs` kalau user minta retry per job.
- **Priority valid 0-4.** Validasi angka; jangan kirim di luar rentang itu.
- `execution_time` opsional, format `YYYY-MM-DD HH:mm:ss`; kalau tidak perlu, omit agar memakai nilai yang ada.
- User dan laporan berbahasa Indonesia.

## Pre-Retry Checklist (tanyakan kalau belum lengkap)

Tanyakan satu pesan singkat yang menyebut parameter yang belum ada, misalnya:
"Sebelum retry, lengkapi: jenis target (campaign/booster/mass report), ID, tanggal, error reason, dan priority 0-4."
Jangan lanjut ke `retry_campaign_job` sebelum kelima hal itu terkonfirmasi. Kalau user cuma kasih job id atau campaign id tanpa priority/reason/tanggal, tetap tanyakan yang kurang.

## Step 1 — Ambil semua Error + reason

1. `get_campaign(id)` untuk meta campaign (status, label, tanggal, keyword, `error_logs`).
2. `list_campaign_error_reasons(id)` untuk daftar reason kanonik. Kalau kosong, cek langsung job list — jangan langsung anggap tidak ada error.
3. `list_campaign_executed_jobs(id=..., status="Error", per_page=100)`; paginate selama `paginate.pages > paginate.page`.
4. Dari tiap job ambil hanya field aman: `_id` (job_id), `platform`, `channel.name`, `bot.username`, `status.detail.error` (reason), `detail.execution_time`, `detail.priority`. **Jangan dump baris mentah** (ada email/otp_key).
5. Kelompokkan per reason dengan Python (`execute_code`) untuk laporan; jangan hitung manual. Jika total Error = 0, laporkan itu dan jangan retry apa pun.

## Step 2 — Retry per job

```text
mcp__cyclops_be_mcp__retry_campaign_job(
  id="<campaign_id>",
  job_id="<job _id>",
  priority=<0|1|2|3|4>
)
```

- Test yang sudah terbukti: campaign `34312`, job_id `6b34ad2f17c8a2be41056944`, reason `Orchestrator error: RPC server not started!`, priority `2` → response `{"message":"Success"}`, jumlah Error campaign turun dari 19 ke 18, job tersebut hilang dari daftar Error.
- Test pada campaign `34288` tidak bisa dilakukan karena saat itu sudah **0 Error** (253 OK + 32 Canceled); selalu cek ulang state terbaru sebelum test.
- Response `"Success"` bukan jaminan job langsung `OK`; job bisa masuk queue/in-progress lalu gagal lagi. Verifikasi dengan read-back (`list_campaign_executed_jobs` status Error / status queue / jobstatus Mongo) sebelum klaim berhasil.
- Kalau ada banyak job, retry satu per satu dengan `retry_campaign_job`; catat hasil per job_id. Kalau tool error/rate-limited, stop dan laporkan yang sudah ter-retry.

## Report Shape

1. Campaign meta singkat.
2. Total Error + breakdown jumlah per reason.
3. Tabel aman: job_id, platform, username, channel, reason.
4. Bagian retry: job_id yang di-retry, priority, response, verifikasi read-back (jumlah Error sebelum → sesudah, status job).
5. Kalau total Error 0, sebutkan dan jelaskan kenapa test tidak dijalankan.
