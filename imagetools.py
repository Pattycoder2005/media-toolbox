"""Image tool pages. The tools themselves run in the visitor's browser (static/images.html)."""
import html
from legal import LAYOUT, footer_links

PAGES = {}


def add(slug, tool, title, desc, group, **params):
    PAGES[slug] = {"tool": tool, "title": title, "desc": desc, "group": group, "params": params}


G_RES, G_CMP, G_CNV, G_CRP, G_FX, G_PDF = "Resize", "Compress", "Convert", "Crop and rotate", "Effects and text", "PDF"

# ---- resize ----
add("resize-image-pixel", "resize", "Resize Image in Pixels", "Set the exact width and height of your photo in pixels.", G_RES, unit="px")
add("resize-image-in-cm", "resize", "Resize Image in Centimeters", "Resize your photo to a size in centimeters.", G_RES, unit="cm", dpi=300)
add("resize-image-in-mm", "resize", "Resize Image in Millimeters", "Resize your photo to a size in millimeters.", G_RES, unit="mm", dpi=300)
add("resize-image-in-inch", "resize", "Resize Image in Inches", "Resize your photo to a size in inches.", G_RES, unit="in", dpi=300)
add("resize-image-to-a4-size", "resize", "Resize Image to A4 Size", "Fit your image on an A4 page (210 x 297 mm).", G_RES, w=210, h=297, unit="mm", dpi=300, fit="contain")
for s, label, w, h, u in [("35mmx45mm", "35 x 45 mm", 35, 45, "mm"), ("3.5cmx4.5cm", "3.5 x 4.5 cm", 3.5, 4.5, "cm"),
                          ("6cmx2cm", "6 x 2 cm", 6, 2, "cm"), ("2x2", "2 x 2 Inch", 2, 2, "in"),
                          ("3x4", "3 x 4 Inch", 3, 4, "in"), ("4x6", "4 x 6 Inch", 4, 6, "in")]:
    add(f"resize-image-to-{s}", "resize", f"Resize Image to {label}", f"Resize your photo to exactly {label}.", G_RES, w=w, h=h, unit=u, dpi=300, fit="cover")
add("resize-signature-to-50mmx20mm", "resize", "Resize Signature to 50 x 20 mm", "Resize a scanned signature to 50 x 20 mm at 300 DPI.", G_RES, w=50, h=20, unit="mm", dpi=300, fit="contain")
add("resize-image-to-600x600-pixel", "resize", "Resize Image to 600 x 600 Pixels", "Make your image exactly 600 x 600 pixels.", G_RES, w=600, h=600, unit="px", fit="cover")
add("passport-size-photo", "resize", "Passport Size Photo Maker", "Crop and resize a photo to 35 x 45 mm at 300 DPI with a white background.", G_RES, w=35, h=45, unit="mm", dpi=300, fit="cover")
add("resize-image-for-instagram", "resize", "Resize Image for Instagram (No Crop)", "Fit your photo on a 1080 x 1080 square with a white background, no cropping.", G_RES, w=1080, h=1080, unit="px", fit="contain")
add("resize-image-for-whatsapp-dp", "resize", "Resize Image for WhatsApp DP", "Make a 500 x 500 profile picture.", G_RES, w=500, h=500, unit="px", fit="cover")
add("resize-image-for-youtube-banner", "resize", "Resize Image for YouTube Banner", "Make a 2560 x 1440 channel banner.", G_RES, w=2560, h=1440, unit="px", fit="cover")

# ---- compress ----
add("compressor", "compress", "Image Compressor", "Make your photo smaller with a quality slider.", G_CMP)
add("reduce-image-size-in-kb", "compress", "Reduce Image Size in KB", "Shrink your photo to a target size in KB.", G_CMP, kb=100)
for kb in [5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 150, 200, 300, 500, 1000, 2000]:
    label = f"{kb // 1000}MB" if kb >= 1000 else f"{kb}KB"
    add(f"compress-image-to-{label.lower()}", "compress", f"Compress Image to {label}", f"Reduce your photo to {label} or less.", G_CMP, kb=kb)

# ---- convert ----
for slug, title, fmt in [("image-converter", "Image Converter", "jpeg"), ("image-to-jpg", "Image to JPG", "jpeg"),
                         ("jpeg-to-png", "JPEG to PNG", "png"), ("png-to-jpeg", "PNG to JPEG", "jpeg"),
                         ("image-to-png", "Image to PNG", "png"), ("webp-to-jpg", "WebP to JPG", "jpeg"),
                         ("webp-to-png", "WebP to PNG", "png"), ("avif-to-jpg", "AVIF to JPG", "jpeg"),
                         ("jfif-to-jpg", "JFIF to JPG", "jpeg")]:
    add(slug, "convert", title, f"{title} online, free.", G_CNV, fmt=fmt)
add("remove-image-metadata", "convert", "Remove Image Metadata", "Strip location, camera and other hidden data (EXIF) from your photo.", G_CNV, fmt="jpeg")
add("image-to-pdf", "pdf", "Image to PDF", "Combine one or more images into a single PDF.", G_PDF)

# ---- crop and rotate ----
add("crop-image", "crop", "Crop Image", "Crop your photo to a standard ratio from the centre.", G_CRP, aspect="4:3")
add("circle-crop", "crop", "Circle Crop", "Crop your photo into a circle (PNG with transparent corners).", G_CRP, aspect="circle")
add("square-image-cropper", "crop", "Square Image Cropper", "Crop your photo to a square.", G_CRP, aspect="1:1")
add("round-corners-image", "crop", "Round Corners of an Image", "Give your photo rounded corners.", G_CRP, aspect="round")
add("change-aspect-ratio", "crop", "Change Aspect Ratio", "Change your image to 16:9, 4:3, 1:1 and more.", G_CRP, aspect="16:9")
add("rotate-image", "rotate", "Rotate Image", "Rotate your photo by 90, 180 or 270 degrees.", G_CRP, angle=90)
add("flip-image", "rotate", "Flip Image", "Flip your photo horizontally or vertically.", G_CRP, angle=0, fh=1)

# ---- effects and text ----
add("grayscale-image", "effects", "Grayscale Image", "Turn your photo gray.", G_FX, filter="grayscale", amt=100)
add("turn-image-to-black-and-white", "effects", "Turn Image to Black and White", "Make a high-contrast black and white copy.", G_FX, filter="bw", amt=50)
add("blur-image", "effects", "Blur Image", "Blur your whole photo.", G_FX, filter="blur", amt=40)
add("pixelate-image", "effects", "Pixelate Image", "Pixelate your whole photo.", G_FX, filter="pixelate", amt=50)
add("image-contrast", "effects", "Image Contrast", "Increase or decrease the contrast of your photo.", G_FX, filter="contrast", amt=65)
add("add-border-to-photo", "border", "Add Border to Photo", "Add a coloured border around your photo.", G_FX, col="#000000")
add("add-white-border-to-photo", "border", "Add White Border to Photo", "Add a white border around your photo.", G_FX, col="#ffffff")
add("add-text-to-image", "text", "Add Text to Image", "Write text on your photo.", G_FX)
add("watermark-image", "text", "Watermark Image", "Add your own text watermark to your photos.", G_FX, pos="tile", op=35, text="© Your name")

ORDER = [G_RES, G_CMP, G_CNV, G_CRP, G_FX, G_PDF]


def related(slug, n=12):
    g = PAGES[slug]["group"]
    return [(s, p) for s, p in PAGES.items() if p["group"] == g and s != slug][:n]


def hub(c):
    body = "<p>Free tools that run in your browser. Your images are never uploaded.</p>"
    for g in ORDER:
        items = "".join(f'<li><a href="/{s}">{html.escape(p["title"])}</a></li>' for s, p in PAGES.items() if p["group"] == g)
        body += f"<h2>{g}</h2><ul>{items}</ul>"
    out = LAYOUT
    for k, v in {"@@TITLE@@": "Image Tools", "@@SITE@@": c["site"], "@@BODY@@": body,
                 "@@CANON@@": f'{c["base"]}/image-tools', "@@LINKS@@": footer_links()}.items():
        out = out.replace(k, v)
    return out
