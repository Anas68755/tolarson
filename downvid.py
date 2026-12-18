from flask import Flask, render_template, request, jsonify
from pathlib import Path
import threading, uuid, yt_dlp, os

app = Flask(__name__)

# Change this if you want downloads somewhere else
DOWNLOAD_DIR = Path("~/Videos/WebDL").expanduser()
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

# In-memory progress store: {task_id: {"status": ..., "progress": ..., "filename": ...}}
tasks = {}

def run_download(task_id: str, url: str, format_id: str):
    outtmpl = str(DOWNLOAD_DIR / "%(title).100s [%(id)s].%(ext)s")

    def hook(d):
        if d["status"] == "downloading":
            tasks[task_id]["status"] = "downloading"
            tasks[task_id]["progress"] = d.get("_percent_str", "0%").strip()
        elif d["status"] == "finished":
            tasks[task_id]["status"] = "processing"
            tasks[task_id]["progress"] = "100%"
        elif d["status"] == "error":
            tasks[task_id]["status"] = "error"
            tasks[task_id]["progress"] = str(d.get("error", "Unknown error"))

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

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        tasks[task_id]["status"] = "completed"
        tasks[task_id]["progress"] = "100%"
        tasks[task_id]["filename"] = Path(filename).name
    except Exception as e:
        tasks[task_id]["status"] = "error"
        tasks[task_id]["progress"] = str(e)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():
    data = request.get_json()
    url = (data.get("url") or "").strip()
    format_id = (data.get("format") or "").strip()

    if not url:
        return jsonify({"error": "URL is required"}), 400

    task_id = str(uuid.uuid4())
    tasks[task_id] = {"status": "queued", "progress": "0%", "filename": None}

    thread = threading.Thread(target=run_download, args=(task_id, url, format_id), daemon=True)
    thread.start()

    return jsonify({"task_id": task_id})


@app.route("/progress/<task_id>")
def progress(task_id):
    return jsonify(tasks.get(task_id, {"status": "unknown", "progress": "0%"}))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
