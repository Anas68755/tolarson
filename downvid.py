#!/usr/bin/env python3
"""
DownVid — video downloader backend (Flask + yt-dlp).

Two ways to run:

  Web app (host it on your phone via Termux, a PC, or a cloud host):
      python downvid.py --serve
      python downvid.py --serve --port 8080

  Plain command line, no UI, no interaction:
      python downvid.py https://www.instagram.com/reel/XXXX/
      python downvid.py < links.txt          (one link per line)

Where files go (first match wins):
      $WEBDL_DIR  ->  ~/storage/movies/WebDL  ->  ~/storage/downloads/WebDL
      ->  ~/Videos/WebDL  ->  ./downloads

The web UI is embedded below (PAGE) — this one file is the whole app, so on
Termux you only need downvid.py + serve.sh. No templates folder required.
"""

from flask import Flask, request, jsonify, send_file, abort
from pathlib import Path
import argparse, os, re, sys, threading, uuid

try:
    import yt_dlp
except ImportError:
    print("yt-dlp is missing — install it with:  pip install -U yt-dlp")
    sys.exit(1)

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Embedded web UI — served at "/". Kept inline so the app stays a single file
# that can be dropped onto a phone (Termux) with nothing else around it.
# ---------------------------------------------------------------------------
PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DownVid</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --bg: #0a0a1a; --card: rgba(18,18,43,.6); --line: rgba(255,255,255,.12);
    --text: #e8e8f0; --dim: #9ca3af;
    --a1: #7c3aed; --a2: #ec4899; --a3: #06b6d4;
  }
  html, body { min-height: 100vh; }
  body {
    font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg); color: var(--text);
    display: flex; align-items: center; justify-content: center;
    padding: 1.25rem; overflow-x: hidden;
  }
  body::before {
    content: ""; position: fixed; inset: 0;
    background:
      radial-gradient(ellipse at 20% 15%, rgba(124,58,237,.28), transparent 55%),
      radial-gradient(ellipse at 85% 25%, rgba(236,72,153,.22), transparent 55%),
      radial-gradient(ellipse at 50% 95%, rgba(6,182,212,.2), transparent 55%);
    z-index: 0;
  }
  .card {
    position: relative; z-index: 1; width: 100%; max-width: 620px;
    background: var(--card); backdrop-filter: blur(22px);
    border: 1px solid var(--line); border-radius: 22px;
    padding: 1.9rem 1.6rem; box-shadow: 0 30px 70px rgba(0,0,0,.5);
  }
  .logo {
    width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center;
    font-size: 22px; margin-bottom: .9rem;
    background: linear-gradient(135deg, var(--a1), var(--a2));
    box-shadow: 0 8px 24px rgba(124,58,237,.45);
  }
  h1 { font-size: 1.45rem; letter-spacing: -.02em; }
  .sub { color: var(--dim); font-size: .86rem; line-height: 1.55; margin: .35rem 0 1.2rem; }
  .sub b { color: #c4b5fd; font-weight: 600; }
  textarea {
    width: 100%; min-height: 96px; resize: vertical;
    background: rgba(0,0,0,.35); color: var(--text);
    border: 1px solid var(--line); border-radius: 14px;
    padding: .8rem .9rem; font-size: .9rem; line-height: 1.5;
    outline: none; transition: border-color .2s;
  }
  textarea:focus { border-color: rgba(167,139,250,.6); }
  .row { display: flex; gap: .6rem; margin-top: .8rem; align-items: stretch; }
  button {
    flex: 1; border: 0; border-radius: 14px; cursor: pointer;
    padding: .85rem 1rem; font-size: .95rem; font-weight: 700; color: #fff;
    background: linear-gradient(135deg, var(--a1), var(--a2));
    box-shadow: 0 10px 26px rgba(124,58,237,.4);
    transition: transform .15s, opacity .2s;
  }
  button:hover { transform: translateY(-1px); }
  button:disabled { opacity: .55; cursor: default; transform: none; }
  .hint { color: var(--dim); font-size: .72rem; margin-top: .55rem; text-align: right; }
  #queue { margin-top: 1.3rem; display: grid; gap: 1rem; }
  .batch { border: 1px solid var(--line); border-radius: 16px; padding: .95rem 1rem; background: rgba(0,0,0,.22); }
  .batch-head { display: flex; justify-content: space-between; align-items: center; font-size: .8rem; color: var(--dim); margin-bottom: .6rem; }
  .chip { padding: .18rem .6rem; border-radius: 999px; font-size: .68rem; font-weight: 700; letter-spacing: .04em; }
  .chip.run { background: rgba(6,182,212,.16); color: #67e8f9; }
  .chip.done { background: rgba(52,211,153,.16); color: #6ee7b7; }
  .chip.fail { background: rgba(248,113,113,.16); color: #fca5a5; }
  .item { padding: .5rem 0; border-top: 1px solid rgba(255,255,255,.06); }
  .item:first-of-type { border-top: 0; }
  .it-top { display: flex; justify-content: space-between; gap: .7rem; align-items: baseline; }
  .it-name { font-size: .84rem; word-break: break-all; }
  .it-name.err { color: #fca5a5; }
  .it-url { color: var(--dim); font-size: .72rem; word-break: break-all; }
  .bar { height: 6px; border-radius: 6px; background: rgba(255,255,255,.09); overflow: hidden; margin: .45rem 0 .1rem; }
  .bar > i { display: block; height: 100%; width: 0; border-radius: 6px; background: linear-gradient(90deg, var(--a3), var(--a1), var(--a2)); transition: width .5s; }
  .it-foot { display: flex; justify-content: space-between; align-items: center; margin-top: .3rem; }
  .st { font-size: .72rem; color: var(--dim); }
  .save {
    display: inline-block; text-decoration: none; color: #fff;
    font-size: .74rem; font-weight: 700; padding: .34rem .8rem; border-radius: 999px;
    background: linear-gradient(135deg, #059669, #10b981);
  }
  .err-txt { color: #fca5a5; font-size: .74rem; margin-top: .3rem; line-height: 1.45; }
  footer { margin-top: 1.4rem; color: var(--dim); font-size: .72rem; line-height: 1.6; text-align: center; }
  .empty { color: var(--dim); font-size: .78rem; text-align: center; padding: .4rem 0 .2rem; }
</style>
</head>
<body>
<main class="card">
  <div class="logo">📥</div>
  <h1>DownVid</h1>
  <p class="sub">Paste video links — they download on the <b>host phone</b> first,
  then you save the finished files right from this page.</p>
  <textarea id="urls" placeholder="https://www.instagram.com/reel/…&#10;https://youtu.be/…  (one link per line)"></textarea>
  <div class="row">
    <button id="go">Download</button>
  </div>
  <div class="hint">Up to 20 links per batch</div>
  <div id="queue"><div class="empty">Nothing in the queue yet.</div></div>
  <footer>Files are kept in the host phone's Movies/WebDL folder.<br>Keep this tab open until your downloads finish.</footer>
</main>
<script>
var queue = document.getElementById('queue');
var goBtn = document.getElementById('go');
var pollTimer = null;

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}

var LABEL = { queued: 'Waiting…', downloading: 'Downloading', processing: 'Processing…',
              completed: 'Done', error: 'Failed' };

function render(tasks) {
  if (!tasks.length) { queue.innerHTML = '<div class="empty">Nothing in the queue yet.</div>'; return; }
  var html = '';
  tasks.forEach(function (t) {
    var done = t.completed + t.failed;
    var cls = t.status === 'running' ? 'run' : (t.failed && !t.completed ? 'fail' : 'done');
    var label = t.status === 'running' ? (done + '/' + t.total + ' · working')
              : t.status === 'completed' ? 'All ' + t.total + ' done ✓'
              : t.status === 'partial' ? (t.completed + ' ✓ / ' + t.failed + ' failed')
              : 'Failed';
    html += '<div class="batch"><div class="batch-head"><span>' + t.total + ' link' + (t.total > 1 ? 's' : '') + '</span>' +
            '<span class="chip ' + cls + '">' + esc(label) + '</span></div>';
    t.items.forEach(function (it, i) {
      var name = it.filename || it.url;
      html += '<div class="item"><div class="it-top"><span class="it-name' + (it.status === 'error' ? ' err' : '') + '">' +
              esc(it.status === 'error' ? it.url : name) + '</span>';
      if (it.status === 'error') {
        html += '</div><div class="err-txt">' + esc(it.error || 'Unknown error') + '</div>';
      } else {
        html += '</div><div class="bar"><i style="width:' + (it.progress || 0) + '%"></i></div>' +
                '<div class="it-foot"><span class="st">' + esc(LABEL[it.status] || it.status) +
                (it.status === 'downloading' ? ' · ' + (it.progress || 0) + '%' : '') + '</span>' +
                (it.file_url ? '<a class="save" href="' + esc(it.file_url) + '">Save to device ↓</a>' : '') +
                '</div>';
      }
      html += '</div>';
    });
    html += '</div>';
  });
  queue.innerHTML = html;
}

var liveTasks = [];  /* [{id, task}] newest first */

function refresh() {
  var pending = false;
  var requests = liveTasks.map(function (entry) {
    return fetch('/progress/' + entry.id)
      .then(function (r) { return r.json(); })
      .then(function (t) { entry.task = t; if (t.status === 'running') pending = true; })
      .catch(function () {});
  });
  Promise.all(requests).then(function () {
    render(liveTasks.map(function (e) { return e.task; }).filter(Boolean));
    if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
    if (pending) pollTimer = setInterval(refresh, 1200);
    if (!pending) goBtn.disabled = false;
  });
}

goBtn.onclick = function () {
  var urls = document.getElementById('urls').value.trim();
  if (!urls) { document.getElementById('urls').focus(); return; }
  goBtn.disabled = true;
  fetch('/download', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ urls: urls })
  }).then(function (r) { return r.json(); }).then(function (d) {
    if (d.error) { alert(d.error); goBtn.disabled = false; return; }
    document.getElementById('urls').value = '';
    liveTasks.unshift({ id: d.task_id, task: null });
    refresh();
  }).catch(function () { alert('Could not reach the server.'); goBtn.disabled = false; });
};
</script>
</body>
</html>"""

DOWNLOAD_DIR = None  # set in main(), so --outdir / WEBDL_DIR work everywhere

# Optional: export browser cookies for login-walled posts (e.g. private Instagram
# content) and point this env var at the file:  YTDLP_COOKIES=/path/cookies.txt
COOKIES_FILE = os.environ.get("YTDLP_COOKIES", "").strip()

MAX_LINKS = 20   # sane cap per batch
MAX_TASKS = 40   # keep memory sane on a long-running phone server

# task store: {task_id: {"total": n, "items": [{url,status,progress,filename,error}]}}
tasks = {}


def pick_download_dir(explicit=None) -> Path:
    """Choose where downloads land. Termux shared storage first, so files are
    visible in the phone's Gallery / Files apps."""
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get("WEBDL_DIR", "").strip()
    if env:
        return Path(env).expanduser()
    home = Path.home()
    for cand in (
        home / "storage" / "movies" / "WebDL",      # Termux shared Movies
        home / "storage" / "downloads" / "WebDL",   # Termux shared Downloads
        home / "Videos" / "WebDL",                  # desktop default
    ):
        if cand.parent.is_dir():
            return cand
    return Path(__file__).resolve().parent / "downloads"  # last resort


def friendly_error(msg: str) -> str:
    low = str(msg).lower()
    rules = [
        (r"unsupported url", "This link isn't supported by yt-dlp — check the URL."),
        (r"login (is )?required|log ?in to (instagram|confirm your)", "Instagram requires a login for this post. Export cookies (see README, YTDLP_COOKIES) to download it."),
        (r"rate.?limit|too many requests|429", "Instagram rate-limited this download — wait a few minutes and try again."),
        (r"private", "This post is private — you need cookies from an account that can see it."),
        (r"requested content is not available|content isn't available", "The post is gone, private, or region-blocked."),
        (r"http error 404|not found", "Removed or wrong link (404)."),
        (r"http error 403|forbidden", "The site refused the download (403). Updating yt-dlp usually fixes this: pip install -U yt-dlp"),
        (r"sign in to confirm|not a bot|confirm you", "The site asked for a bot-check/login. Pass browser cookies (YTDLP_COOKIES env, see README) or try again later."),
        (r"unable to download webpage|timed? ?out|temporary failure|connection", "Network problem while fetching the page — check your connection and retry."),
        (r"no video (formats|could be found)|no media found", "No downloadable video found at this link."),
    ]
    for pat, friendly in rules:
        if re.search(pat, low):
            return friendly
    return str(msg)[:300]


def run_one(task_id: str, idx: int, url: str, format_id: str):
    outtmpl = str(DOWNLOAD_DIR / "%(title).100s [%(id)s].%(ext)s")
    item = tasks[task_id]["items"][idx]

    def hook(d):
        if d["status"] == "downloading":
            item["status"] = "downloading"
            total_b = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total_b:
                item["progress"] = round((d.get("downloaded_bytes") or 0) / total_b * 100)
        elif d["status"] == "finished":
            item["status"] = "processing"
            item["progress"] = 100

    opts = {
        "outtmpl": outtmpl,
        "format": format_id if format_id else "bv*+ba/b",
        "merge_output_format": "mp4",
        "progress_hooks": [hook],
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "retries": 3,
    }
    if COOKIES_FILE and os.path.isfile(COOKIES_FILE):
        opts["cookiefile"] = COOKIES_FILE

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        item["status"] = "completed"
        item["progress"] = 100
        item["filename"] = Path(filename).name
    except Exception as e:
        item["status"] = "error"
        item["error"] = friendly_error(e)


def cli_download(urls, format_id: str) -> int:
    """Headless mode: download links straight to the folder, no web UI."""
    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            done = d.get("downloaded_bytes") or 0
            if total:
                speed = d.get("speed")
                sp = f"  {speed / 1e6:.1f} MB/s" if speed else ""
                print(f"\r  {int(done / total * 100):3d}%{sp} ", end="", flush=True)
        elif d["status"] == "finished":
            print("\r  100%  processing…")

    opts = {
        "outtmpl": str(DOWNLOAD_DIR / "%(title).100s [%(id)s].%(ext)s"),
        "format": format_id if format_id else "bv*+ba/b",
        "merge_output_format": "mp4",
        "progress_hooks": [hook],
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "retries": 3,
    }
    if COOKIES_FILE and os.path.isfile(COOKIES_FILE):
        opts["cookiefile"] = COOKIES_FILE

    fails = 0
    for u in urls:
        print(f"\n→ {u}")
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(u, download=True)
                print(f"  Saved: {Path(ydl.prepare_filename(info)).name}")
        except Exception as e:
            fails += 1
            print(f"  ✗ {friendly_error(e)}")
    ok = len(urls) - fails
    print(f"\nDone — {ok}/{len(urls)} saved to {DOWNLOAD_DIR}")
    return 1 if fails else 0


@app.route("/")
def index():
    return PAGE


@app.route("/health")
def health():
    return jsonify({"ok": True, "app": "downvid", "version": "1.3.0"})


@app.route("/download", methods=["POST"])
def download():
    data = request.get_json(silent=True) or {}
    raw = data.get("urls") or data.get("url") or ""
    format_id = (data.get("format") or "").strip()

    urls = [u.strip() for u in str(raw).splitlines() if u.strip()]
    if not urls:
        return jsonify({"error": "Paste at least one URL"}), 400
    urls = urls[:MAX_LINKS]

    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        "total": len(urls),
        "items": [
            {"url": u, "status": "queued", "progress": 0, "filename": None, "error": None}
            for u in urls
        ],
    }

    # Memory guard for a long-lived server: drop the oldest finished task.
    if len(tasks) > MAX_TASKS:
        for old_id, old in list(tasks.items()):
            if all(i["status"] in ("completed", "error") for i in old["items"]):
                tasks.pop(old_id, None)
                break

    # One thread per link — they all download together, like the UI promises.
    for idx, u in enumerate(urls):
        threading.Thread(target=run_one, args=(task_id, idx, u, format_id), daemon=True).start()

    return jsonify({"task_id": task_id, "count": len(urls)})


@app.route("/progress/<task_id>")
def progress(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({"status": "unknown", "total": 0, "completed": 0, "failed": 0, "items": []})

    items = task["items"]
    statuses = [i["status"] for i in items]
    completed = statuses.count("completed")
    failed = statuses.count("error")

    if completed == task["total"]:
        status = "completed"
    elif completed + failed == task["total"]:
        status = "partial" if completed else "error"
    else:
        status = "running"

    # Attach a per-file download link for anything that finished — this is what
    # lets a *visitor* pull the video back off the host (e.g. your phone).
    out = []
    for idx, i in enumerate(items):
        row = dict(i)
        if i["status"] == "completed" and i["filename"]:
            row["file_url"] = f"/file/{task_id}/{idx}"
        out.append(row)

    return jsonify({
        "status": status,
        "total": task["total"],
        "completed": completed,
        "failed": failed,
        "items": out,
    })


@app.route("/file/<task_id>/<int:idx>")
def serve_file(task_id, idx):
    """Stream a finished download back to whoever asked for it."""
    task = tasks.get(task_id)
    if not task or not (0 <= idx < len(task["items"])):
        abort(404)
    item = task["items"][idx]
    if item["status"] != "completed" or not item["filename"]:
        abort(404)

    # Strictly inside DOWNLOAD_DIR, name only — no path traversal.
    target = (DOWNLOAD_DIR / Path(item["filename"]).name).resolve()
    if target.parent != DOWNLOAD_DIR.resolve() or not target.is_file():
        abort(404)

    return send_file(target, as_attachment=True, download_name=item["filename"])


@app.after_request
def add_cors(resp):
    # Lets the hosted GitHub Pages UI talk to this server if you deploy it
    # (e.g. Render/Railway) or run it on another machine on your LAN.
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


def main():
    global DOWNLOAD_DIR
    p = argparse.ArgumentParser(
        description="DownVid — video downloader (web server, or plain CLI with links)")
    p.add_argument("links", nargs="*",
                   help="links to download directly, no web UI (e.g. an Instagram reel URL)")
    p.add_argument("--serve", action="store_true",
                   help="run the web app (default when no links are given)")
    p.add_argument("--port", type=int, default=int(os.environ.get("PORT", "5000")),
                   help="port for --serve (default: $PORT or 5000)")
    p.add_argument("--host", default="0.0.0.0", help="bind address (default: 0.0.0.0)")
    p.add_argument("--format", default="", help="yt-dlp format string, CLI mode only")
    p.add_argument("--outdir", default="", help="where downloads are saved")
    args = p.parse_args()

    links = list(args.links)
    if not links and not args.serve and not sys.stdin.isatty():
        links = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]

    DOWNLOAD_DIR = pick_download_dir(args.outdir or None)
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    if links and not args.serve:
        sys.exit(cli_download(links, args.format))

    print(f"DownVid — saving files to: {DOWNLOAD_DIR}")
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
