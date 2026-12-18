# icon-gen

Thirteen standalone, single-file web apps live in this repository. Each `*.html` file is a complete app — open it directly in a browser or via GitHub Pages, no build step needed. The root `index.html` is the hub: it links to every app, and every app links back to it.

**Live:** https://anas68755.github.io/icon-gen/

## What's inside

| File | App | Description |
|---|---|---|
| `index.html` | **Gratool** | منصّة أدوات مستقبلية بواجهة نيون حديثة وسريعة — a futuristic tools platform with a modern, fast neon interface. The hub page of the collection. |
| `pc.html` | **أرشيف الألعاب الشامل** | Comprehensive game archive — النسخة الموثّقة بعد التحقق من الإنترنت (the internet-verified edition). |
| `mobile.html` | **Neon Icon Forge** | Icon maker studio — build icons from emoji, images, and layers. |
| `omega.html` | **Omega Neon OS** | Omega Neon OS interface — tasks, notes, habits, pomodoro, and a toolbox in one neon dashboard. |
| `BatchPhotoEditor.html` | **Batch Photo Editor Ultra** | Crop, scale, rotate, filter, watermark, and rename many photos at once — 100% local. |
| `AudioStudioPro.html` | **Audio Studio Pro** | Convert, merge, and normalize audio (MP3/WAV/M4A/OGG/FLAC/AAC), edit ID3 tags, export ZIP. |
| `SpriteGridCutter.html` | **Sprite Cutter** | Slice sprite sheets into frames with a variable grid or freeform selection. |
| `apps/darb-al-harf.html` | **ضَرب الحَرف — Darb al-Ḥarf** | Pocket type foundry — ورشة نوعٍ متجوّلة: cut, ink, and proof your own letterforms. |
| `apps/maqam.html` | **مختبر المقام — Maqam Lab** | Interactive Arabic maqam music lab — Originals Vol. Two. |
| `apps/mirrorseal.html` | **الخَتم المعكوس — Mirrorseal** | Engrave mirrored wax seals so they read true — a craft game. |
| `Workbench_Studio.html` | **Workbench Studio** | Local-first creator suite: browse a folder, edit code and images, inspect 3D models, export GLB. |
| `Database Builder.html` | **Database Builder** | Describe your data in plain sentences — get tables, relations, and SQL for MySQL/Postgres/SQLite/MSSQL. |
| `TimeBend.html` | **TimeBend** | عمرك بالثواني ومعنى الزمن — your age in seconds, life stats, and time visualizations. |
| `templates/index.html` + `downvid.py` | **DownVid** | Video downloader UI — run `downvid.py` (Flask + yt-dlp) locally to serve it. |

## Run locally

No installation or server required — open any of the HTML files in a modern browser. All apps run client-side. The one exception is **DownVid**: its UI (`templates/index.html`) talks to the local Flask backend — `pip install flask yt-dlp && python downvid.py`, then open http://localhost:5000.

## License

MIT — see [LICENSE](LICENSE).
