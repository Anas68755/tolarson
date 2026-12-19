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
| `templates/index.html` + `downvid.py` | **DownVid** | Video downloader UI — GitHub Pages serves the interface only; downloads run through `downvid.py` (Flask + yt-dlp), which you run locally or deploy. See [DownVid & GitHub Pages](#downvid--github-pages). |

## Run locally

No installation or server required — open any of the HTML files in a modern browser. All apps run client-side. The one exception is **DownVid**: its UI (`templates/index.html`) talks to the Flask backend — `pip install flask yt-dlp && python downvid.py`, then open http://localhost:5000.

## DownVid & GitHub Pages

GitHub Pages is **static hosting only** — it can serve the DownVid interface, but it cannot run Python, so downloads started from the hosted page will always fail there (the page itself now detects this and shows a setup panel instead of a cryptic error).

Two ways to actually download:

1. **On your computer (easiest):** `pip install flask yt-dlp && python downvid.py`, then open http://localhost:5000. The UI shows a green "Connected" chip when the server is reachable.
2. **On your phone / from the hosted page (no PC needed):** deploy `downvid.py` to any free Python host — the repo ships ready-to-use files (`render.yaml`, `requirements.txt`): on [Render](https://render.com), choose *Blueprint* and point it at this repo, or on any host start with `gunicorn downvid:app --bind 0.0.0.0:$PORT`. Then open the DownVid page, tap the status chip and paste your server's `https://…` URL. It is saved in the browser and tested immediately.

**Instagram notes** — reels and posts usually work; if one fails:

- Keep yt-dlp fresh (`pip install -U yt-dlp`) — Instagram changes its site often, and old extractors break.
- Login-walled or private posts need cookies: export them with a browser extension to `cookies.txt` and start the server with `YTDLP_COOKIES=/path/cookies.txt python downvid.py`.
- Cloud-hosted servers share IPs that Instagram rate-limits more aggressively than your home connection — expect more "try again later" errors there.

## License

MIT — see [LICENSE](LICENSE).
