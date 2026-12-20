# icon-gen

Thirteen standalone, single-file web apps live in this repository. Each `*.html` file is a complete app — open it directly in a browser or via GitHub Pages, no build step needed. The root `index.html` is the hub: it links to every app, and every app links back to it.

**Live:** https://anas68755.github.io/icon-gen/

## What's inside

| File | App | Description |
|---|---|---|
| `index.html` | **GRATOOL TV** | قناة الأدوات — the hub rebuilt as an old CRT television: the 13 apps are "programs" on 4 channels (تصميم / صوت / ألعاب / أدوات). Switch channels with the knob or keyboard (1–4, arrows, P, G), enjoy the static burst between switches, and find every link in the TV guide below the set. |
| `pc.html` | **أرشيف الألعاب الشامل** | Comprehensive game archive — النسخة الموثّقة بعد التحقق من الإنترنت (the internet-verified edition). |
| `mobile.html` | **Neon Icon Forge** | Icon maker studio — build icons from emoji, images, and layers. |
| `omega.html` | **Omega Neon OS** | Omega Neon OS interface — tasks, notes, habits, pomodoro, and a toolbox in one neon dashboard. |
| `BatchPhotoEditor.html` | **Batch Photo Editor Ultra** | Crop, scale, rotate, filter, watermark, and rename many photos at once — 100% local. |
| `AudioStudioPro.html` | **Audio Studio Pro** | Convert, merge, and normalize audio (MP3/WAV/M4A/OGG/FLAC/AAC), edit ID3 tags, export ZIP. |
| `SpriteGridCutter.html` | **Sprite Cutter** | Slice sprite sheets into frames with a variable grid or freeform selection. |
| `darb-al-harf.html` | **ضَرب الحَرف — Darb al-Ḥarf** | Pocket type foundry — ورشة نوعٍ متجوّلة: cut, ink, and proof your own letterforms. |
| `maqam.html` | **مختبر المقام — Maqam Lab** | Interactive Arabic maqam music lab — Originals Vol. Two. |
| `mirrorseal.html` | **الخَتم المعكوس — Mirrorseal** | Engrave mirrored wax seals so they read true — a craft game. |
| `Workbench_Studio.html` | **Workbench Studio** | Local-first creator suite: browse a folder, edit code and images, inspect 3D models, export GLB. |
| `Database Builder.html` | **Database Builder** | Describe your data in plain sentences — get tables, relations, and SQL for MySQL/Postgres/SQLite/MSSQL. |
| `TimeBend.html` | **TimeBend** | عمرك بالثواني ومعنى الزمن — your age in seconds, life stats, and time visualizations. |
| `unavaib.html` + `downvid.py` + `serve.sh` | **DownVid** | Video downloader (YouTube / Instagram / TikTok / Pinterest / X) — the web slot shows a placeholder; the real app is `downvid.py` (Flask + yt-dlp, web UI embedded in the single file). Turn **your phone** into the server with `bash serve.sh` (Termux): public https link + QR code, finished files stream back to visitors. See [DownVid](#downvid--host-it-on-your-phone-termux). |

## Run locally

No installation or server required — open any of the HTML files in a modern browser. All apps run client-side. The one exception is **DownVid**, a real server you run somewhere: `pip install flask yt-dlp && python downvid.py --serve`, then open http://localhost:5000. The web UI is embedded in `downvid.py` itself — one file is the whole app.

## DownVid — host it on your phone (Termux)

`downvid.py` is a complete downloader app in a single file (Flask + yt-dlp, web UI embedded). GitHub Pages can only serve static files — to make downloads actually work, the server has to run somewhere, and your phone can be that somewhere: anyone with your link pastes URLs into the page, the videos download **on your phone**, and each visitor saves the finished files right from the same page.

**Setup (once)** — install [Termux](https://f-droid.org/en/packages/com.termux/) (the Play Store build is outdated), open it, and pull the two files you need:

```bash
pkg install -y curl
curl -fLO https://raw.githubusercontent.com/Anas68755/tolarson/main/downvid.py https://raw.githubusercontent.com/Anas68755/tolarson/main/serve.sh
```

**Every time you want the server live:**

```bash
bash serve.sh
```

`serve.sh` does everything in one shot (safe to rerun any time):

- **First run:** installs python, flask, yt-dlp, qrencode and the `cloudflared` tunnel binary; runs `termux-setup-storage` once (tap **Allow**) so files land in **Movies/WebDL**, visible in the phone's Gallery/Files apps.
- **Every run:** takes a wake lock so Android doesn't freeze the server, starts `downvid.py` on port 8080, then opens a free [TryCloudflare](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-trycloudflare/) tunnel and prints:
  - a **public https link** like `https://…trycloudflare.com` — no account needed — plus a **QR code** for sharing;
  - a **Wi-Fi-only link** `http://<phone-ip>:8080` as a fallback.

Anyone with the link opens the page, pastes one or more video links (up to 20 per batch), watches live progress bars, and each finished item gets a **Save to device** button that streams the file back off your phone to them.

**Headless mode (no UI, no interaction):** `python downvid.py <link>` — or `python downvid.py < links.txt` — downloads straight to `Movies/WebDL` with console progress; exits non-zero if anything failed.

Practical notes:

- Install Termux from [F-Droid](https://f-droid.org/en/packages/com.termux/) (the Play Store build is outdated).
- Keep the Termux app open while serving and set **Settings → Apps → Termux → Battery → Unrestricted**; `termux-wake-lock` covers the rest.
- Every download costs your data twice (down to your phone, then up to the visitor) — Wi-Fi recommended, and very large files are most reliable over the Wi-Fi link.
- Stop with **Ctrl+C** — it also releases the wake lock and closes the tunnel.
- Prefer a cloud host instead? The same single file runs anywhere: `pip install flask yt-dlp gunicorn && gunicorn downvid:app --bind 0.0.0.0:$PORT`.

### Instagram notes

Reels and posts usually work; if one fails:

- Keep yt-dlp fresh (`pip install -U yt-dlp`) — Instagram changes its site often, and old extractors break.
- Login-walled or private posts need cookies: export them with a browser extension to `cookies.txt` (in the same folder) and start the server with `YTDLP_COOKIES=$PWD/cookies.txt bash serve.sh`.
- Your own phone is actually the *best* place to run this: a residential/mobile IP gets rate-limited far less than shared cloud IPs.

## License

MIT — see [LICENSE](LICENSE).
