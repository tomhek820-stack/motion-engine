"""Brand kit: brand.json = {"name": ..., "handle": "@x", "logo": "logo.png", "font": "Font.ttf", "colors": {"accent": "#..", "accent2": "#..", "bg": "#..", "panel": "#.."}, "watermark": true}"""
import os, json
def load(path):
    d = json.load(open(path, encoding='utf-8')); base = os.path.dirname(os.path.abspath(path))
    for k in ('logo', 'font'):
        if d.get(k) and not os.path.isabs(d[k]): d[k] = os.path.join(base, d[k])
        if d.get(k) and not os.path.exists(d[k]): print(f"WARNING: brand kit {k} not found: {d[k]}"); d[k] = None
    return d
