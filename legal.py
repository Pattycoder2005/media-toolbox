"""Legal / info pages. These are TEMPLATES, not legal advice: have a lawyer review them."""
import datetime

NAV = [("about", "About"), ("terms", "Terms of use"), ("privacy", "Privacy policy"),
       ("copyright", "Copyright / DMCA"), ("contact", "Contact")]

LAYOUT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@TITLE@@ | @@SITE@@</title>
<meta name="description" content="@@TITLE@@ for @@SITE@@.">
<link rel="canonical" href="@@CANON@@">
<link rel="stylesheet" href="/static/style.css">
</head><body>
<header><div class="in navbar"><a class="logo" href="/">@@SITE@@</a><nav class="nav"><a href="/">Home</a><a href="/resize-image-pixel">Resize</a><a href="/compressor">Compress</a><a href="/image-converter">Convert</a><a href="/crop-image">Crop</a><a href="/image-to-pdf">PDF</a><a href="/video-audio-tools">Video &amp; Audio</a></nav></div></header>
<div class="hero slim"><h1>@@TITLE@@</h1></div>
<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <span>@@TITLE@@</span></nav>
<main class="doc card-doc">@@BODY@@</main>
<footer>@@LINKS@@</footer>
</body></html>"""


def footer_links():
    return " &middot; ".join(f'<a href="/{s}">{n}</a>' for s, n in NAV)


def bodies(c):
    d = datetime.date.today().strftime("%B %d, %Y")
    site, email, mb = c["site"], c["email"], c["max_mb"]
    return {
        "about": ("About", f"""
<p>{site} is a free set of online tools for working with your own audio and video files:
convert them, extract audio, compress them and trim them. It also lets you save media from
<strong>archive.org</strong> and <strong>Wikimedia Commons</strong>, which host openly licensed and
public-domain material.</p>
<p>We do not offer downloads from YouTube, Instagram, Facebook, Snapchat, TikTok or similar
services, because those services do not permit it.</p>
<p>Questions? See the <a href="/contact">contact page</a>.</p>"""),
        "terms": ("Terms of use", f"""
<p><em>Last updated: {d}</em></p>
<p>By using {site} you agree to these terms. If you do not agree, do not use the site.</p>
<h2>1. What the service does</h2>
<p>The site processes media files that you upload, and fetches files from a small list of open sources
(archive.org and Wikimedia Commons) at your request.</p>
<h2>2. Your responsibilities</h2>
<ul>
<li>You may only upload or download content that you own, that is in the public domain, that is openly
licensed, or that you otherwise have permission to use.</li>
<li>You must follow the licence of any content you download, including credit to the author where required.</li>
<li>You must not use the site to infringe copyright, break the law, or bypass the terms of any other website.</li>
<li>You must not abuse, overload or attempt to disrupt the service, or use automated tools to send many requests.</li>
</ul>
<h2>3. Your files</h2>
<p>You keep all rights to your files. We use them only to perform the action you request. Files are
deleted automatically (see the <a href="/privacy">privacy policy</a>). Uploads are limited to {mb} MB.</p>
<h2>4. Copyright complaints</h2>
<p>We respond to valid notices. See the <a href="/copyright">copyright page</a>. We may remove content and
block users who repeatedly infringe.</p>
<h2>5. No warranty</h2>
<p>The service is provided "as is" and "as available", without warranties of any kind. Results may contain
errors, and the service may be unavailable at times.</p>
<h2>6. Limitation of liability</h2>
<p>To the extent permitted by law, we are not liable for any loss or damage arising from your use of the site.</p>
<h2>7. Changes and contact</h2>
<p>We may update these terms. Continued use means you accept the updated terms.
Contact: <a href="mailto:{email}">{email}</a>.</p>"""),
        "privacy": ("Privacy policy", f"""
<p><em>Last updated: {d}</em></p>
<h2>What we collect</h2>
<ul>
<li><strong>Files you upload:</strong> used only to perform the action you request. The uploaded file is deleted
as soon as processing finishes. The result is deleted after you download it, or automatically within about 15 minutes.</li>
<li><strong>Images in the image tools:</strong> these tools run entirely in your browser. Your images are not uploaded to our server.</li>
<li><strong>Links you enter:</strong> used only to fetch the file you asked for.</li>
<li><strong>Technical logs:</strong> our hosting provider and server may log your IP address, browser type and the
pages requested, for security, abuse prevention and rate limiting.</li>
</ul>
<h2>What we do not do</h2>
<p>We do not require accounts, do not sell personal data, and do not look at the content of your files except as needed to process them.</p>
<h2>Cookies and advertising</h2>
<p>The site itself does not set tracking cookies. If advertising or analytics (for example Google AdSense or
Google Analytics) is added, those services may use cookies, and this policy will be updated to say so.</p>
<h2>Service providers</h2>
<p>The site is run on third-party hosting infrastructure, which processes data on our behalf.</p>
<h2>Your rights and contact</h2>
<p>Depending on where you live you may have rights to access or delete personal data. Contact us at
<a href="mailto:{email}">{email}</a>.</p>"""),
        "copyright": ("Copyright and DMCA", f"""
<p>{site} respects the rights of creators. We do not host a library of user content: files you upload are
processed temporarily and not shared with anyone, and downloads are limited to archive.org and Wikimedia Commons.</p>
<h2>Report an infringement</h2>
<p>If you believe material was processed or served through this site in a way that infringes your copyright, email
<a href="mailto:{email}">{email}</a> with:</p>
<ul>
<li>Your name and contact details.</li>
<li>A description of the work and where it can be found.</li>
<li>The address (URL) or details of the material you want removed.</li>
<li>A statement that you have a good-faith belief the use is not authorised by the owner, the law or the licence.</li>
<li>A statement, under penalty of perjury, that the information is accurate and that you are the owner or authorised to act for them.</li>
<li>Your physical or electronic signature.</li>
</ul>
<h2>Counter-notice</h2>
<p>If you think material was removed by mistake, email the same address with your contact details, a description
of the material, and a statement that you believe the removal was a mistake.</p>
<h2>Repeat infringers</h2>
<p>We may block users who repeatedly infringe copyright.</p>"""),
        "contact": ("Contact", f"""
<p>Email: <a href="mailto:{email}">{email}</a></p>
<p>For copyright notices, please follow the steps on the <a href="/copyright">copyright page</a>.</p>"""),
    }


def render(slug, c):
    b = bodies(c)
    if slug not in b:
        return None
    title, body = b[slug]
    html = LAYOUT
    for k, v in {"@@TITLE@@": title, "@@SITE@@": c["site"], "@@BODY@@": body,
                 "@@CANON@@": f'{c["base"]}/{slug}', "@@LINKS@@": footer_links()}.items():
        html = html.replace(k, v)
    return html
