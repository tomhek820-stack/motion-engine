"""Optional asset download (needs internet once): Arabic fonts (Tajawal/Almarai, OFL) and the full Lucide icon set (ISC)."""
import os, io, json, tarfile, urllib.request
from .core import CACHE
FONTS = {"Tajawal-ExtraBold.ttf": "ofl/tajawal", "Tajawal-Bold.ttf": "ofl/tajawal", "Tajawal-Medium.ttf": "ofl/tajawal",
         "Almarai-ExtraBold.ttf": "ofl/almarai", "Almarai-Bold.ttf": "ofl/almarai"}
def _get(url, timeout=60): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "motion-engine"}), timeout=timeout).read()
def fetch_fonts():
    d = os.path.join(CACHE, "fonts"); os.makedirs(d, exist_ok=True); ok = 0
    for fn, path in FONTS.items():
        dst = os.path.join(d, fn)
        if os.path.exists(dst) and os.path.getsize(dst) > 10000: ok += 1; continue
        try: open(dst, "wb").write(_get(f"https://github.com/google/fonts/raw/main/{path}/{fn}")); ok += 1; print("font", fn)
        except Exception as e: print("font failed", fn, e)
    return ok
def fetch_lucide():
    d = os.path.join(CACHE, "lucide")
    if os.path.isdir(d) and len(os.listdir(d)) > 500: return d
    os.makedirs(d, exist_ok=True)
    try:
        meta = json.loads(_get("https://registry.npmjs.org/lucide-static/latest"))
        data = _get(meta["dist"]["tarball"], 180)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
            n = 0
            for m in t.getmembers():
                if m.name.startswith("package/icons/") and m.name.endswith(".svg"):
                    open(os.path.join(d, os.path.basename(m.name)), "wb").write(t.extractfile(m).read()); n += 1
        print("lucide icons:", n, "version", meta.get("version"))
    except Exception as e: print("lucide failed:", e)
    return d
def fetch_all():
    f = fetch_fonts(); d = fetch_lucide(); return f, len(os.listdir(d)) if os.path.isdir(d) else 0
def setup_icons():
    from . import svgicons
    svgicons.add_dir(os.path.join(CACHE, "lucide"))
