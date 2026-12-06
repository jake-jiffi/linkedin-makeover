#!/usr/bin/env python3
"""
Render a LinkedIn banner (1584 x 396, exported at 2x) without any paid image tool.

Two modes, tried in order:

1. HTML mode (best looking): render an HTML file with a headless Chromium.
   Uses Playwright if installed, otherwise a Chrome/Chromium/Edge binary on PATH
   or in the usual install locations.

       python3 render_banner.py ../templates/banner.html --out banner.png
       python3 render_banner.py ../templates/banner.html --out banner-guides.png --guides

2. PIL mode (fallback, no browser): draw a clean banner from a JSON spec.
   Needs Pillow (pip install pillow).

       python3 render_banner.py --spec banner.json --out banner.png

   banner.json example:
       {"bg": "#EEF4FF", "ink": "#0B1B3A", "accent": "#3B6CF6",
        "eyebrow": "For first-time founders",
        "headline": "Pricing that sells itself. Without the guesswork.",
        "chips": ["Award 2026", "10 years at X"],
        "logos": ["logos/a.png", "logos/b.png"],
        "font": "/path/to/font.ttf"}

If neither works, the script prints a Canva brief instead (see references/05-visuals.md).
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

W, H, SCALE = 1584, 396, 2

CHROME_CANDIDATES = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        p = shutil.which(c) or (c if os.path.exists(c) else None)
        if p:
            return p
    return None


def render_html(html, out, guides):
    url = pathlib.Path(html).resolve().as_uri() + ("?guides=1" if guides else "")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
            pg.goto(url)
            pg.wait_for_timeout(400)
            pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": W, "height": H})
            b.close()
        return "playwright"
    except Exception as e:  # not installed, or browsers never downloaded
        if not isinstance(e, ImportError):
            sys.stderr.write(f"Playwright failed ({e.__class__.__name__}), trying Chrome directly\n")
    chrome = find_chrome()
    if not chrome:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               f"--user-data-dir={tmp}", f"--window-size={W},{H}",
               f"--force-device-scale-factor={SCALE}", f"--screenshot={os.path.abspath(out)}",
               "--virtual-time-budget=1500", url]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        if r.returncode != 0 or not os.path.exists(out):
            sys.stderr.write(r.stderr[-800:])
            return None
    return "chrome"


def render_pil(spec, out, guides):
    from PIL import Image, ImageDraw, ImageFont

    s = json.load(open(spec, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(spec))
    S = SCALE
    img = Image.new("RGB", (W * S, H * S), s.get("bg", "#EEF4FF"))
    d = ImageDraw.Draw(img)

    def font(size, bold=False):
        path = s.get("font_bold" if bold else "font")
        for cand in [path, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", "Arial.ttf"]:
            if not cand:
                continue
            try:
                return ImageFont.truetype(cand, size * S)
            except OSError:
                continue
        try:
            return ImageFont.load_default(size=size * S)  # Pillow >= 10.1
        except TypeError:
            return ImageFont.load_default()

    accent, ink = s.get("accent", "#3B6CF6"), s.get("ink", "#0B1B3A")
    # soft accent circle top right
    d.ellipse([(W - 260) * S, -200 * S, (W + 200) * S, 240 * S], fill=_tint(accent, s.get("bg", "#EEF4FF"), .82))

    x, y = 500 * S, 56 * S
    if s.get("eyebrow"):
        d.text((x, y), s["eyebrow"].upper(), font=font(20, True), fill=accent)
        y += 40 * S
    # wrap headline to ~900px
    size = s.get("headline_size", 52)
    bottom = (H - 120 if s.get("logos") else H - 70) * S  # leave room for chips (and logos)
    while True:
        hf = font(size, True)
        lines = _wrap(d, s.get("headline", ""), hf, 950 * S)
        fits = y + len(lines) * int(size * 1.12) * S + 52 * S <= bottom
        if fits or size <= 30:
            break
        size -= 2
    if not fits:
        sys.stderr.write("Headline is too long for the banner. Aim for 12 words or fewer.\n")
    for line in lines:
        d.text((x, y), line, font=hf, fill=ink)
        y += int(size * 1.12) * S
    y += 14 * S
    cf = font(18)
    cx = x
    for c in s.get("chips", []):
        tw = d.textlength(c, font=cf)
        d.rounded_rectangle([cx, y, cx + tw + 28 * S, y + 38 * S], radius=19 * S, fill="#FFFFFF")
        d.text((cx + 14 * S, y + 8 * S), c, font=cf, fill="#51607A")
        cx += tw + 40 * S

    logos = [p for p in (os.path.join(base, l) for l in s.get("logos", [])) if os.path.exists(p)]
    if logos:
        lx, ly, col = 500 * S, (H - 70) * S, (W - 564 - 120) * S // max(len(logos), 1)
        d.text((lx, ly + 8 * S), "TRUSTED BY", font=font(15, True), fill="#51607A")
        lx += 120 * S
        for i, path in enumerate(logos):
            lg = Image.open(path).convert("RGBA")
            lg.thumbnail((130 * S, 34 * S))
            cxl = lx + i * col + (col - lg.width) // 2
            img.paste(lg, (cxl, ly + (34 * S - lg.height) // 2), lg)

    if guides:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([0, 160 * S, 470 * S, H * S], fill=(255, 0, 0, 50), outline=(220, 0, 0, 255), width=3)
        od.rectangle([0, 0, 120 * S, H * S], fill=(255, 140, 0, 35))
        od.rectangle([(W - 120) * S, 0, W * S, H * S], fill=(255, 140, 0, 35))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    img.save(out)
    return "pil"


def _tint(hex_a, hex_b, t):
    a = [int(hex_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_b[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(int(a[k] * (1 - t) + b[k] * t) for k in range(3))


def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


CANVA_BRIEF = """No renderer worked here. Make it in Canva instead:
1. canva.com > Create a design > search "LinkedIn Background Photo" (1584 x 396).
2. Background: the lightest tint of your brand colour.
3. Keep the bottom-left ~30% x 60% empty (your photo covers it).
4. Right of that: one short headline (<= 12 words, >= 44px), 2-3 proof chips.
5. Optional single row of client logos along the bottom, same height, centred in columns.
6. Download as PNG and upload it yourself from Edit intro > camera icon on the banner."""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", nargs="?", help="HTML file to render (HTML mode)")
    ap.add_argument("--spec", help="JSON spec for PIL mode")
    ap.add_argument("--out", default="banner.png")
    ap.add_argument("--guides", action="store_true", help="draw photo/mobile danger zones (for review only)")
    a = ap.parse_args()

    if not a.html and not a.spec:
        ap.error("give an HTML file to render, or --spec banner.json for Pillow mode")
    for f in (a.html, a.spec):
        if f and not os.path.exists(f):
            ap.error(f"file not found: {f}")

    how = None
    if a.html:
        how = render_html(a.html, a.out, a.guides)
        if not how:
            sys.stderr.write("No working headless browser found for HTML mode.\n")
    if not how and a.spec:
        try:
            how = render_pil(a.spec, a.out, a.guides)
        except ImportError:
            sys.stderr.write("Pillow isn't installed (pip install pillow).\n")
    if not how:
        if a.html and not a.spec:
            sys.stderr.write("Tip: write a small JSON spec and rerun with --spec to use Pillow instead.\n")
        print(CANVA_BRIEF)
        sys.exit(2)
    print(f"Rendered {a.out} via {how} at {W * SCALE}x{H * SCALE}")


if __name__ == "__main__":
    main()
