---
name: cyclops-retry-job
description: Use when retrying Cyclops Error jobs by date or id.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cyclops, retry, jobs, priority, mcp]
    related_skills: [cyclops-campaign-triage, cyclops-upload-check]
---

# Cyclops Retry Error Job (per job + priority)

## When to Use

Use when the user asks to list Cyclops Error jobs with their error reasons and/or retry failed jobs **per job** with priority 0-4. Bisa untuk **satu ID** atau **banyak ID**, dan bisa berdasarkan **tanggal** (mis. "campaign tanggal 29 desember", "campaign hari ini", "booster & mass report tanggal 29 desember"). Bisa menangani campaign, booster, dan mass report sekaligus untuk satu atau beberapa tanggal. Uses `cyclops-be-mcp` dan `cyclops-mongo-mcp`.

## Rules

- **Retry adalah mutasi eksternal.** Baca daftar error dulu; eksekusi retry hanya kalau user minta retry/test dengan target jelas. Sebutkan action type, ID/tanggal, reason, dan priority yang dipakai sebelum eksekusi.
- **Jangan menebak / mengisi sendiri parameter yang tidak diberikan user.** Sebelum retry, WAJIB ada semua parameter berikut; kalau ada yang kosong, **tanya user dulu dan jangan eksekusi retry**:
  1. **Priority**: angka 0-4
  2. **Error reason**: reason apa saja yang mau di-retry (atau konfirmasi kalau user memang minta semua reason)
  3. **Action type**: campaign / booster / mass report (boleh lebih dari satu kalau user menyebut beberapa; jangan asumsikan "semua" kalau tidak disebut)
  4. **Target**: ID spesifik **atau** tanggal (bisa satu tanggal, beberapa tanggal, "hari ini WIB", "kemarin", dll)
- Jangan menganggap "semua error" = semua reason kalau user belum menyebut reason; tanyakan dulu. Jangan memakai priority campaign/job sebagai default tanpa persetujuan user. Jangan pakai tanggal hari ini secara otomatis kalau user tidak menyebut tanggal.
- **Tidak terbatas satu ID.** Kalau user memberi tanggal, resolve **semua entity** pada action type tersebut yang cocok tanggal itu (campaign/booster/mass report), lalu retry per job dari semua entity yang punya Error dengan reason yang diminta. Kalau user memberi ID, pakai ID itu saja.
- **User cukup memberikan ID target atau tanggal, bukan job id.** Agent yang mengambil `job_id` (`_id`) dari hasil executed jobs; jangan minta user menghafal job id.
- **Per job, bukan per campaign.** Retry selalu satu job per call sesuai action type: `retry_campaign_job`, `retry_booster_job`, atau `retry_mass_report_job`; `id` di tool = ID campaign/booster/mass report, `job_id` = `_id` job. Jangan pakai `retry_*_failed_jobs` / `retry_*_queue_jobs` kalau user minta retry per job.
- **Priority valid 0-4.** Validasi angka; jangan kirim di luar rentang itu.
- `execution_time` opsional, format `YYYY-MM-DD HH:mm:ss`; kalau tidak perlu, omit agar memakai nilai yang ada.
- User dan laporan berbahasa Indonesia.

## Pre-Retry Checklist (tanyakan kalau belum lengkap)

Tanyakan satu pesan singkat yang menyebut parameter yang belum ada, misalnya:
"Sebelum retry, lengkapi: action (campaign/booster/mass report), priority 0-4, error reason, dan target ID atau tanggal."
Jangan lanjut ke tool retry sebelum keempat hal itu terkonfirmasi. Kalau user cuma bilang "retry campaign 29 desember", tetap tanyakan priority dan reason yang belum disebut.

Contoh request yang valid:
- "Retry 1 job Error campaign 34288 tanggal 2026-12-29 reason 'PostUrl not found' priority 2."
- "Retry semua job Error campaign + booster tanggal 29 Desember reason 'slow internet' priority 4."
- "Cek error mass report hari ini, lalu retry reason 'Service restarted/stopped' priority 1."

## Step 1 — Resolve target dan ambil semua Error + reason

1. Normalisasi tanggal ke `YYYY-MM-DD` (WIB). "Hari ini" = tanggal sekarang WIB; dukung beberapa tanggal sekaligus.
2. Tentukan action type yang diminta (bisa Campaign, Booster, Mass Report, atau kombinasi). Untuk setiap action, resolve daftar entity ID:

| Action | List entity | List executed jobs | Reason list | Retry tool |
|---|---|---|---|---|
| Campaign | `list_campaigns(date_start=<tgl>, date_finish=<tgl>, per_page=100)` | `list_campaign_executed_jobs(id, status="Error", error_reason=...)` | `list_campaign_error_reasons(id)` | `retry_campaign_job(id, job_id, priority)` |
| Booster | `list_boosters(date=[<tgl>, <tgl>], per_page=100)` | `list_booster_executed_jobs(id, status="Error", error_reason=...)` | `list_booster_error_reasons(id)` | `retry_booster_job(id, job_id, priority)` |
| Mass Report | `list_mass_reports(start_date=<tgl>, end_date=<tgl>, per_page=100)` | `list_mass_report_executed_jobs(id, status="Error", error_reason=...)` | `list_mass_report_error_reasons(id)` | `retry_mass_report_job(id, job_id, priority)` |

   - Paginate list entity dan executed jobs selama `paginate.pages > paginate.page` (per_page max 100).
   - Kalau user memberi ID spesifik, skip listing berdasarkan tanggal dan langsung pakai ID tersebut.
   - Kalau user memberi tanggal + action, ambil semua ID entity pada tanggal itu; kalau beberapa tanggal, ulangi untuk setiap tanggal dan dedupe ID.
3. Untuk setiap entity, ambil reason kanonik dengan tool reason list; cocokkan dengan error reason yang diminta user. Kalau user minta semua reason, pakai semua reason yang muncul. Kalau reason tidak cocok persis, laporkan/konfirmasi — jangan retry reason lain.
4. Tarik executed jobs `status="Error"` untuk setiap entity + reason yang cocok. Dari tiap job ambil hanya field aman: `_id` (job_id), action type, entity ID, `platform`, `channel.name`, `bot.username`, `status.detail.error` (reason), `detail.execution_time`, `detail.priority`. **Jangan dump baris mentah** (ada email/otp_key).
5. Kelompokkan per action, entity, dan reason dengan Python (`execute_code`) untuk laporan; jangan hitung manual. Jika total Error = 0, laporkan itu dan jangan retry apa pun.

## Step 2 — Retry per job

```text
retry_campaign_job(id="<campaign_id>", job_id="<job _id>", priority=<0|1|2|3|4>)
retry_booster_job(id="<booster_id>", job_id="<job _id>", priority=<0|1|2|3|4>)
retry_mass_report_job(id="<mass_report_id>", job_id="<job _id>", priority=<0|1|2|3|4>)
```

- Sebelum batch retry besar, tampilkan ringkasan jumlah target/job; kalau user sudah eksplisit meminta retry, lanjut. Kalau belum jelas, konfirmasi dulu.
- Test yang sudah terbukti: campaign `34312`, job_id `6b34ad2f17c8a2be41056944`, reason `Orchestrator error: RPC server not started!`, priority `2` → response `{"message":"Success"}`, jumlah Error campaign turun dari 19 ke 18, job tersebut hilang dari daftar Error.
- Response `"Success"` bukan jaminan job langsung `OK`; job bisa masuk queue/in-progress lalu gagal lagi. Verifikasi dengan read-back (`list_*_executed_jobs` status Error / status queue / jobstatus Mongo) sebelum klaim berhasil.
- Retry satu per satu sesuai `job_id`; catat hasil per job (action, entity_id, job_id, platform, username, priority, response). Kalau tool error/rate-limited, stop dan laporkan yang sudah ter-retry.

## Report Shape

1. Kriteria target: action type, tanggal/ID, reason, priority.
2. Jumlah entity yang diperiksa per action + total job Error + breakdown jumlah per reason.
3. Tabel aman: action, entity_id, job_id, platform, username, channel, reason.
4. Bagian retry: job_id yang di-retry, priority, response, verifikasi read-back (jumlah Error sebelum → sesudah, status job).
5. Kalau total Error 0, sebutkan dan jelaskan kenapa retry tidak dijalankan.
