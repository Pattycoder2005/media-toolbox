# Media Toolbox

Free online tools for **your own** audio/video files (convert, compress, trim) plus a downloader limited to
**archive.org** and **Wikimedia Commons**. Includes terms, privacy, DMCA, about and contact pages,
per-tool SEO pages, `robots.txt` and `sitemap.xml`.

It does NOT download from YouTube, Instagram, Facebook, Snapchat, TikTok, etc.

## Run locally
    pip install -r requirements.txt     # ffmpeg must be installed
    python app.py                        # http://localhost:5000

## Settings (environment variables)
| Name | Default | Meaning |
|---|---|---|
| SITE_NAME | Media Toolbox | Name shown on pages |
| SITE_URL | (auto) | Your public address, e.g. https://yourdomain.com |
| CONTACT_EMAIL | contact@example.com | **Change this.** Shown on legal pages |
| MAX_UPLOAD_MB | 100 | Upload size limit |
| MAX_DOWNLOAD_MB | 200 | Open-source download size limit |
| MAX_SECONDS | 1800 | Length limit for archive.org items |

## Docker
    docker build -t media-toolbox .
    docker run -p 8000:8000 -e SITE_URL=https://yourdomain.com -e CONTACT_EMAIL=you@yourdomain.com media-toolbox

## Before going public
- Set CONTACT_EMAIL to an address you read.
- Have a lawyer review the pages in `legal.py` (they are templates, not legal advice).
- Respond to copyright notices promptly.
