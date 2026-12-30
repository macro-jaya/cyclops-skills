# Browser Recipes (MCP desktop per platform)

Pakai server MCP desktop yang ditugaskan untuk platform tersebut (satu platform satu server). Mapping default: Twitter → `desktop-200`, Instagram → `desktop-204`, TikTok → `desktop-205`, Facebook → `desktop-136`, YouTube → `desktop-137` (boleh ditukar/acak antar run asalkan tetap 1 platform = 1 server). Sesuaikan nama tool `desktop_136` di contoh menjadi server yang ditugaskan. Jangan campur dua platform di server yang sama dalam satu run.

Pakai `browser_navigate` ke `detail.profile_url`, lalu `browser_evaluate` dengan fungsi async berikut. Beri jeda **5 detik** antar akun. Kalau captcha/login muncul → STOP dan lapor sesuai SKILL.md.

## X / Twitter

Buka profil, lalu ambil post + link `/status/`:

```js
async () => {
  await new Promise(r => setTimeout(r, 3000));
  return {
    url: location.href,
    title: document.title,
    text: document.body.innerText.slice(0, 2500),
    links: [...document.querySelectorAll('a[href*="/status/"]')]
      .slice(0, 30).map(a => a.href)
  };
}
```

Cocokkan caption `detail.text` dengan teks post. Ambil link `/status/<id>` yang cocok.

## Facebook

Profil tanpa login sering cuma menampilkan `Log in` dan grid foto. Ambil link foto `set=pb.` lalu cek caption lewat fetch:

```js
async () => {
  const cap = "ISI_CAPTION_DETAIL_TEXT";
  const links = [...new Set(
    [...document.querySelectorAll('a[href*="photo/?fbid="]')]
      .map(a => a.href).filter(h => h.includes('set=pb.'))
  )];
  const out = [];
  for (const u of links.slice(0, 12)) {
    try {
      const t = await (await fetch(u)).text();
      out.push({u, match: t.includes(cap)});
      if (t.includes(cap)) return {match: u, total: links.length, checked: out};
    } catch (e) { out.push({u, err: String(e)}); }
    await new Promise(r => setTimeout(r, 200));
  }
  return {match: null, total: links.length, checked: out};
}
```

Kalau `match` ketemu, buka URL foto itu lalu ambil URL post:

```js
async () => {
  await new Promise(r => setTimeout(r, 1200));
  return {
    hasCaption: document.body.innerText.includes('Garis Kemiskinan'),
    posts: [...document.querySelectorAll('a[href*="/posts/"]')]
      .map(a => a.href.split('?')[0]).slice(0, 5)
  };
}
```

## TikTok

Buka profil, tunggu. Kalau muncul `Something went wrong`, klik tombol Refresh lalu tunggu ~10 detik. **Kalau captcha muncul setelah Refresh → STOP, jangan solve.**

```js
async () => {
  await new Promise(r => setTimeout(r, 4000));
  let clicked = false;
  if (document.body.innerText.includes('Something went wrong')) {
    const b = [...document.querySelectorAll('button')]
      .find(x => x.innerText.trim() === 'Refresh');
    if (b) { b.click(); clicked = true; await new Promise(r => setTimeout(r, 10000)); }
  }
  const links = [...new Set([...document.querySelectorAll('a[href]')].map(a => a.href))]
    .filter(h => /\/(video|photo)\//.test(h));
  return {
    clicked, count: links.length, first: links.slice(0, 10),
    captcha: document.body.innerText.includes('Drag the slider'),
    wrong: document.body.innerText.includes('Something went wrong')
  };
}
```

Untuk `post-media` gambar, post TikTok biasanya `/photo/<id>`, bukan `/video/<id>`. Buka kandidat `/photo/` atau `/video/` lalu baca caption dari `document.body.innerText`:

```js
async () => {
  await new Promise(r => setTimeout(r, 2500));
  return {
    title: document.title,
    text: document.body.innerText.slice(0, 800),
    hasCaption: document.body.innerText.includes('Garis Kemiskinan')
  };
}
```

## Catatan

- `fetch` halaman `/photo/` TikTok **tidak cukup** karena datanya di-render client-side; harus buka halamannya dengan browser.
- Jangan dump record job mentah (ada email/otp_key); hanya ambil field aman.
- Simpan hasil per akun ke JSON lokal agar bisa dihitung dan diverifikasi tanpa mengandalkan ingatan.
