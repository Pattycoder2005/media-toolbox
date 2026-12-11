import os, re, uuid, shutil, tempfile, threading, subprocess, time, json, datetime
import urllib.request, urllib.parse
from flask import Flask, request, jsonify, send_file, Response
import yt_dlp
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import legal
import imagetools
import html as htmllib

SITE_NAME = os.environ.get("SITE_NAME", "Media Toolbox")
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")          # e.g. https://yourdomain.com
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "contact@example.com")
MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", 100))
MAX_DOWNLOAD_MB = int(os.environ.get("MAX_DOWNLOAD_MB", 200))
MAX_SECONDS = int(os.environ.get("MAX_SECONDS", 1800))
FFMPEG_TIMEOUT = int(os.environ.get("FFMPEG_TIMEOUT", 240))
UA = "Mozilla/5.0 (compatible; MediaToolbox/1.0)"

app = Flask(__name__, static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
limiter = Limiter(get_remote_address, app=app, default_limits=["120 per hour"], storage_uri="memory://")

VIDEO_EXT = {"mp4", "mov", "mkv", "webm", "avi", "m4v", "3gp", "flv", "ogv"}
AUDIO_EXT = {"mp3", "m4a", "wav", "aac", "ogg", "opus", "flac", "oga"}

# ---------- SEO pages ----------
PAGES = {
    "mp4-to-mp3-converter": ("convert", "MP4 to MP3 Converter",
        "Convert your own video or audio files to MP3, M4A, WAV or MP4 online. Free, no sign-up."),
    "video-compressor": ("compress", "Video Compressor",
        "Make your own video files smaller online. Choose a compression level and download the MP4."),
    "video-trimmer": ("trim", "Video Trimmer",
        "Cut a section out of your own video online. Enter a start and end time and download the clip."),
    "open-license-video-downloader": ("download", "Open-Licence Video Downloader",
        "Save public-domain and openly licensed videos and audio from archive.org and Wikimedia Commons."),
}
LEGAL_SLUGS = [s for s, _ in legal.NAV]


def base_url():
    return SITE_URL or request.host_url.rstrip("/")


def ctx():
    return {"site": SITE_NAME, "email": CONTACT_EMAIL, "max_mb": MAX_UPLOAD_MB, "base": base_url()}


def tool_page(slug="", path=None):
    html = open(os.path.join(app.static_folder, "index.html"), encoding="utf-8").read()
    if slug:
        tab, h1, desc = PAGES[slug]
        title = f"{h1} – Free Online | {SITE_NAME}"
    else:
        tab, h1 = "convert", "Convert, compress and trim your media files"
        title = f"{SITE_NAME} – Free Online Video & Audio Tools"
        desc = "Convert video to MP3, compress and trim your own files, and save open-licence media from archive.org and Wikimedia Commons."
    for k, v in {"{{TITLE}}": title, "{{DESC}}": desc, "{{CANON}}": f"{base_url()}/{slug if path is None else path}",
                 "{{TAB}}": tab, "{{H1}}": h1, "{{SITE}}": SITE_NAME}.items():
        html = html.replace(k, v)
    return Response(html, mimetype="text/html")


POPULAR = ["passport-size-photo", "reduce-image-size-in-kb", "resize-image-pixel", "resize-image-in-cm", "compressor",
           "image-to-pdf", "image-converter", "image-to-jpg", "circle-crop", "add-text-to-image", "watermark-image",
           "rotate-image", "remove-image-metadata", "resize-image-for-instagram"]


ICONS = {"Resize": "📐", "Compress": "🗜️", "Convert": "🔄", "Crop and rotate": "✂️", "Effects and text": "🎨", "PDF": "📄"}


def home_page(hub=False):
    page = open(os.path.join(app.static_folder, "home.html"), encoding="utf-8").read()
    esc = htmllib.escape
    tag = lambda p: esc((p["title"] + " " + p["desc"] + " " + p["group"]).lower(), quote=True)
    card = lambda s, p, sub="": f'<a class="card" href="/{s}" data-t="{tag(p)}">{esc(p["title"])}<span>{esc(sub or p["group"])}</span></a>'
    popular = ""
    if not hub:
        cards = "".join(card(s, imagetools.PAGES[s]) for s in POPULAR if s in imagetools.PAGES)
        popular = f'<section class="grp" id="pop"><h2><span class="ic">⭐</span>Most used tools</h2><div class="grid">{cards}</div></section>'
    groups = ""
    for g in imagetools.ORDER:
        items = [(s, p) for s, p in imagetools.PAGES.items() if p["group"] == g]
        cards = "".join(f'<a class="card sm" href="/{s}" data-t="{tag(p)}">{esc(p["title"])}</a>' for s, p in items)
        groups += (f'<section class="grp"><h2><span class="ic">{ICONS.get(g, "")}</span>{g}'
                   f'<small>{len(items)} tools</small></h2><div class="grid">{cards}</div></section>')
    extra = ""
    if not hub:
        extra = ('<section class="grp"><h2><span class="ic">🎬</span>Video and audio</h2><div class="grid">'
                 '<a class="card" href="/video-audio-tools" data-t="video audio mp3 mp4 convert compress trim archive.org wikimedia download">'
                 'Video and audio tools<span>Convert, compress, trim, open-licence downloads</span></a></div></section>')
    if hub:
        title, h1 = f"All Image Tools – Free Online | {SITE_NAME}", "All image tools"
        lead = "Resize, compress, convert, crop and edit. Pick a tool or search below."
        desc, canon = "Every free image tool in one place: resize, compress, convert, crop, rotate, add text, make PDFs and more.", base_url() + "/image-tools"
    else:
        title, h1 = f"Free Online Image Tools – Resize, Compress, Convert & Edit | {SITE_NAME}", "Compress, resize and edit pictures"
        lead = "Free image tools that run in your browser. Your photos are never uploaded."
        desc, canon = ("Resize photos in pixels, cm or inches, compress images to 50KB or 100KB, convert JPG, PNG and WebP, "
                       "make passport photos and PDFs. Free and private."), base_url() + "/"
    for k, v in {"{{TITLE}}": esc(title), "{{DESC}}": esc(desc), "{{CANON}}": canon, "{{SITE}}": esc(SITE_NAME),
                 "{{H1}}": esc(h1), "{{LEAD}}": esc(lead), "{{COUNT}}": str(len(imagetools.PAGES)),
                 "{{POPULAR}}": popular, "{{GROUPS}}": groups, "{{EXTRA}}": extra}.items():
        page = page.replace(k, v)
    return Response(page, mimetype="text/html")


@app.get("/")
def index():
    return home_page()


def image_page(slug):
    t = imagetools.PAGES[slug]
    page = open(os.path.join(app.static_folder, "images.html"), encoding="utf-8").read()
    rel = "".join(f'<a class="card sm" href="/{s}">{htmllib.escape(x["title"])}</a>' for s, x in imagetools.related(slug))
    cfg = json.dumps({"tool": t["tool"], "params": t["params"]}).replace("</", "<\\/")
    title = f'{t["title"]} – Free Online | {SITE_NAME}'
    for k, v in {"{{TITLE}}": htmllib.escape(title), "{{DESC}}": htmllib.escape(t["desc"]),
                 "{{H1}}": htmllib.escape(t["title"]), "{{CANON}}": f"{base_url()}/{slug}",
                 "{{SITE}}": htmllib.escape(SITE_NAME), "{{RELATED}}": rel, "{{CONFIG}}": cfg}.items():
        page = page.replace(k, v)
    return Response(page, mimetype="text/html")


@app.get("/<slug>")
def pages(slug):
    if slug == "video-audio-tools":
        return tool_page(path=slug)
    if slug == "image-tools":
        return home_page(hub=True)
    if slug in imagetools.PAGES:
        return image_page(slug)
    if slug in PAGES:
        return tool_page(slug)
    html = legal.render(slug, ctx())
    if html:
        return Response(html, mimetype="text/html")
    return "Not found", 404


@app.after_request
def bust_css(resp):
    if resp.mimetype == "text/html" and not resp.direct_passthrough:
        v = int(os.path.getmtime(os.path.join(app.static_folder, "style.css")))
        resp.set_data(resp.get_data().replace(b'/static/style.css"', f'/static/style.css?v={v}"'.encode()))
    return resp


@app.get("/robots.txt")
def robots():
    return Response(f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {base_url()}/sitemap.xml\n", mimetype="text/plain")


@app.get("/sitemap.xml")
def sitemap():
    urls = [base_url() + "/"] + [f"{base_url()}/{s}" for s in list(PAGES) + ["image-tools", "video-audio-tools"] + list(imagetools.PAGES) + LEGAL_SLUGS]
    body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                    + body + "</urlset>", mimetype="application/xml")


# ---------- helpers ----------
def err(msg, code=400):
    return jsonify(error=msg), code


@app.errorhandler(413)
def too_big(e):
    return err(f"File is too large (limit {MAX_UPLOAD_MB} MB).", 413)


@app.errorhandler(429)
def too_many(e):
    return err("Too many requests. Wait a minute and try again.", 429)


JOBS = {}


def add_job(tmp, path, name):
    job = uuid.uuid4().hex
    JOBS[job] = {"dir": tmp, "file": path, "name": name, "t": time.time()}
    return job


def sweeper():
    while True:
        time.sleep(300)
        now = time.time()
        for k, j in list(JOBS.items()):
            if now - j["t"] > 900:
                JOBS.pop(k, None)
                shutil.rmtree(j["dir"], ignore_errors=True)


threading.Thread(target=sweeper, daemon=True).start()


def stem(name):
    s = os.path.splitext(os.path.basename(name or "file"))[0]
    s = re.sub(r"[^\w\- ]+", "", s).strip()[:60]
    return s or "output"


def parse_time(v):
    v = (v or "").strip()
    if not v:
        return None
    if re.fullmatch(r"\d+(\.\d+)?", v):
        return float(v)
    m = re.fullmatch(r"(?:(\d+):)?(\d{1,2}):(\d{1,2}(?:\.\d+)?)", v)
    if m:
        h, mi, sec = m.groups()
        return int(h or 0) * 3600 + int(mi) * 60 + float(sec)
    raise ValueError("Use seconds or mm:ss, for example 90 or 1:30.")


# ---------- converter / editor ----------
def build_cmd(action, src, tmp, is_video, form):
    ff = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if action == "audio":
        fmt = form.get("audio_format", "mp3")
        q = form.get("audio_quality", "192")
        fmt = fmt if fmt in {"mp3", "m4a", "wav"} else "mp3"
        q = q if q in {"128", "192", "320"} else "192"
        out = os.path.join(tmp, "out." + fmt)
        codec = {"mp3": ["-c:a", "libmp3lame", "-b:a", q + "k"],
                 "m4a": ["-c:a", "aac", "-b:a", q + "k"],
                 "wav": ["-c:a", "pcm_s16le"]}[fmt]
        return ff + ["-i", src, "-vn"] + codec + [out], out, "", fmt
    if not is_video:
        raise ValueError("This tool needs a video file.")
    out = os.path.join(tmp, "out.mp4")
    if action == "mp4":
        return ff + ["-i", src, "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                     "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], out, "", "mp4"
    if action == "compress":
        crf = {"light": "26", "balanced": "30", "strong": "34"}.get(form.get("level"), "30")
        return ff + ["-i", src, "-c:v", "libx264", "-preset", "veryfast", "-crf", crf,
                     "-vf", "scale='min(1280,iw)':-2", "-c:a", "aac", "-b:a", "128k",
                     "-movflags", "+faststart", out], out, "-compressed", "mp4"
    if action == "trim":
        start = parse_time(form.get("start")) or 0
        end = parse_time(form.get("end"))
        if end is None or end <= start:
            raise ValueError("End time must be later than the start time.")
        return ff + ["-ss", str(start), "-i", src, "-t", str(end - start), "-c:v", "libx264",
                     "-preset", "veryfast", "-crf", "23", "-c:a", "aac",
                     "-movflags", "+faststart", out], out, "-trimmed", "mp4"
    raise ValueError("Unknown action.")


@app.post("/api/process")
@limiter.limit("6 per minute;60 per hour")
def process():
    if request.form.get("confirm") != "yes":
        return err("Please confirm that you own this file or have permission to use it.")
    f = request.files.get("file")
    if not f or not f.filename:
        return err("Choose a file first.")
    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in VIDEO_EXT | AUDIO_EXT:
        return err("Unsupported file type. Use a common video or audio file.")
    tmp = tempfile.mkdtemp(prefix="mt_")
    src = os.path.join(tmp, "in." + ext)
    try:
        f.save(src)
        cmd, out, suffix, out_ext = build_cmd(request.form.get("action"), src, tmp, ext in VIDEO_EXT, request.form)
        r = subprocess.run(cmd, capture_output=True, timeout=FFMPEG_TIMEOUT)
        if r.returncode != 0 or not os.path.exists(out):
            app.logger.error("ffmpeg failed: %s", r.stderr.decode("utf-8", "ignore")[-500:])
            raise RuntimeError("Could not process this file. It may be damaged or use an unsupported format.")
    except ValueError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return err(str(e))
    except subprocess.TimeoutExpired:
        shutil.rmtree(tmp, ignore_errors=True)
        return err("Processing took too long. Try a smaller or shorter file.", 408)
    except RuntimeError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return err(str(e), 422)
    finally:
        if os.path.exists(src):
            os.remove(src)  # uploaded file is deleted right away
    return jsonify(job=add_job(tmp, out, f"{stem(f.filename)}{suffix}.{out_ext}"))


# ---------- open-source downloads (archive.org / Wikimedia Commons only) ----------
MEDIA_EXT = VIDEO_EXT | AUDIO_EXT


def classify(url):
    try:
        u = urllib.parse.urlparse(url)
    except ValueError:
        return None
    if u.scheme not in ("http", "https"):
        return None
    host = (u.hostname or "").lower()
    if (host == "archive.org" or host.endswith(".archive.org")) and u.path.startswith("/details/"):
        return "archive"
    if host == "upload.wikimedia.org":
        return "direct"
    if host == "commons.wikimedia.org" and u.path.startswith("/wiki/File:"):
        return "commons"
    return None


WM_HOSTS = {"upload.wikimedia.org", "commons.wikimedia.org"}


def wm_open(url, timeout=20):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout)
    if (urllib.parse.urlparse(r.geturl()).hostname or "") not in WM_HOSTS:
        r.close()
        raise ValueError("Unexpected redirect.")
    return r


def commons_lookup(url):
    title = urllib.parse.unquote(urllib.parse.urlparse(url).path[len("/wiki/"):])
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "titles": title, "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "format": "json"})
    with wm_open(api) as r:
        data = json.loads(r.read(2_000_000))
    page = next(iter(data["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    if not ii["url"].startswith("https://upload.wikimedia.org/"):
        raise ValueError("bad url")
    if not (ii.get("mime", "").startswith(("video/", "audio/")) or ii.get("mime") == "application/ogg"):
        raise ValueError("This file is not audio or video.")
    meta = ii.get("extmetadata", {})
    clean = lambda k: re.sub(r"<[^>]+>", "", meta.get(k, {}).get("value", "")) or None
    return {"title": title[5:], "url": ii["url"], "size": ii.get("size"),
            "license": clean("LicenseShortName"), "author": clean("Artist")}


def fetch_direct(url, dest):
    limit = MAX_DOWNLOAD_MB * 1024 * 1024
    total = 0
    with wm_open(url, 30) as r, open(dest, "wb") as out:
        while True:
            chunk = r.read(1024 * 256)
            if not chunk:
                break
            total += len(chunk)
            if total > limit:
                raise ValueError(f"File is larger than {MAX_DOWNLOAD_MB} MB.")
            out.write(chunk)


def direct_name(url):
    name = urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(url).path))
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in MEDIA_EXT:
        raise ValueError("Only audio and video files are supported.")
    return stem(name) + "." + ext


@app.post("/api/open/info")
@limiter.limit("20 per minute")
def open_info():
    url = ((request.json or {}).get("url") or "").strip()
    kind = classify(url)
    if not kind:
        return err("Only links from archive.org (item pages) and Wikimedia Commons are supported.")
    try:
        if kind == "archive":
            with yt_dlp.YoutubeDL({"quiet": True, "noplaylist": True, "playlist_items": "1"}) as ydl:
                d = ydl.extract_info(url, download=False)
            if (d.get("duration") or 0) > MAX_SECONDS:
                return err(f"Item is too long (limit {MAX_SECONDS // 60} minutes).", 413)
            thumb = d.get("thumbnail")
            return jsonify(kind=kind, title=d.get("title"), author=d.get("uploader"), license=d.get("license"),
                           thumbnail=thumb if thumb and thumb.startswith("https://") else None,
                           can_audio=True)
        if kind == "commons":
            c = commons_lookup(url)
            return jsonify(kind=kind, title=c["title"], author=c["author"], license=c["license"],
                           size=c["size"], can_audio=False)
        return jsonify(kind=kind, title=direct_name(url), author=None, license=None, can_audio=False)
    except ValueError as e:
        return err(str(e))
    except Exception as e:
        app.logger.error("open_info failed for %s: %s", url, e)
        return err("Couldn't read that link. Check that it is a public item.", 422)


@app.post("/api/open/download")
@limiter.limit("5 per minute;40 per hour")
def open_download():
    body = request.json or {}
    url = (body.get("url") or "").strip()
    if body.get("confirm") is not True:
        return err("Please confirm that you have the right to use this content.")
    kind = classify(url)
    if not kind:
        return err("Unsupported link.")
    tmp = tempfile.mkdtemp(prefix="mt_")
    try:
        if kind == "archive":
            opts = {"quiet": True, "noplaylist": True, "playlist_items": "1",
                    "outtmpl": os.path.join(tmp, "%(title).80s.%(ext)s"),
                    "match_filter": yt_dlp.utils.match_filter_func(f"duration <= {MAX_SECONDS}"),
                    "max_filesize": MAX_DOWNLOAD_MB * 1024 * 1024, "format": "b/bv*+ba"}
            if body.get("audio"):
                opts["format"] = "bestaudio/best"
                opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            files = os.listdir(tmp)
            if not files:
                raise ValueError("Nothing could be downloaded (the file may be too large or too long).")
            path, name = os.path.join(tmp, files[0]), files[0]
        else:
            if kind == "commons":
                c = commons_lookup(url)
                file_url, name = c["url"], direct_name(c["url"])
            else:
                file_url, name = url, direct_name(url)
            path = os.path.join(tmp, name)
            fetch_direct(file_url, path)
    except ValueError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return err(str(e))
    except Exception as e:
        app.logger.error("open_download failed for %s: %s", url, e)
        shutil.rmtree(tmp, ignore_errors=True)
        return err("Download failed. Try again later.", 500)
    return jsonify(job=add_job(tmp, path, name))


@app.get("/api/file/<job>")
def get_file(job):
    j = JOBS.pop(job, None)
    if not j:
        return "This download has expired. Please run it again.", 404
    resp = send_file(j["file"], as_attachment=True, download_name=j["name"])
    threading.Timer(120, shutil.rmtree, args=(j["dir"],), kwargs={"ignore_errors": True}).start()
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
