from flask import Flask, render_template, request, jsonify
from pathlib import Path
import threading, uuid, os, re

import yt_dlp

app = Flask(__name__)

# Change this if you want downloads somewhere else
DOWNLOAD_DIR = Path("~/Videos/WebDL").expanduser()
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Optional: export browser cookies for login-walled posts (e.g. private Instagram
# content) and point this env var at the file:  YTDLP_COOKIES=/path/cookies.txt
COOKIES_FILE = os.environ.get("YTDLP_COOKIES", "").strip()

MAX_LINKS = 20  # sane cap per batch

# task store: {task_id: {"total": n, "items": [{url,status,progress,filename,error}]}}
tasks = {}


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


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"ok": True, "app": "downvid", "version": "1.1.0"})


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

    return jsonify({
        "status": status,
        "total": task["total"],
        "completed": completed,
        "failed": failed,
        "items": items,
    })


@app.after_request
def add_cors(resp):
    # Lets the hosted GitHub Pages UI talk to this server if you deploy it
    # (e.g. Render/Railway) or run it on another machine on your LAN.
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


if __name__ == "__main__":
    # Cloud hosts (Render, Railway, ...) inject the port via $PORT; localhost keeps 5000.
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
