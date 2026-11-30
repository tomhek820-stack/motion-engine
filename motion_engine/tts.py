"""Offline Arabic TTS via Supertonic 3 on sherpa-onnx (no API keys). Each sentence is synthesised separately, so sentence
boundaries are known exactly and are passed to the planner."""
import os, glob, wave, json, subprocess, tarfile, urllib.request
import numpy as np

MODEL_NAME = "sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
MODEL_URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{MODEL_NAME}.tar.bz2"
DEFAULT_DIR = os.path.join(os.path.expanduser("~"), ".cache", "motion_engine")

def ensure_model(model_dir=None):
    base = model_dir or os.path.join(DEFAULT_DIR, MODEL_NAME)
    if os.path.isdir(base) and glob.glob(os.path.join(base, "*.onnx")): return base
    os.makedirs(os.path.dirname(base), exist_ok=True); tgz = base + ".tar.bz2"
    print(f"downloading Supertonic 3 model (~300MB) -> {tgz}", flush=True)
    urllib.request.urlretrieve(MODEL_URL, tgz)
    with tarfile.open(tgz, "r:bz2") as t: t.extractall(os.path.dirname(base))
    os.remove(tgz)
    if not os.path.isdir(base): raise SystemExit(f"model archive did not contain {base}")
    return base

def _find(base, pat):
    m = sorted(glob.glob(os.path.join(base, pat)))
    if not m: raise SystemExit(f"model file {pat} not found in {base}")
    return m[0]

def load_engine(model_dir=None, threads=2):
    try: import sherpa_onnx
    except ImportError: raise SystemExit("sherpa_onnx is not installed. Try: pip install sherpa-onnx  (Termux: see README, needs sherpa-onnx >= 1.13.8)")
    base = ensure_model(model_dir)
    kw = dict(duration_predictor=_find(base, "duration_predictor*.onnx"), text_encoder=_find(base, "text_encoder*.onnx"),
              vector_estimator=_find(base, "vector_estimator*.onnx"), vocoder=_find(base, "vocoder*.onnx"),
              tts_json=_find(base, "tts.json"), unicode_indexer=_find(base, "unicode_indexer.bin"), voice_style=_find(base, "voice.bin"))
    try: sup = sherpa_onnx.OfflineTtsSupertonicModelConfig(**kw)
    except TypeError as e:
        raise SystemExit(f"sherpa_onnx API mismatch ({e}). Fields available: {[a for a in dir(sherpa_onnx.OfflineTtsSupertonicModelConfig) if not a.startswith('_')]}")
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sup, num_threads=threads, debug=False, provider="cpu"))
    return sherpa_onnx, sherpa_onnx.OfflineTts(cfg)

def synth(sherpa, tts, text, sid=0, lang="ar", speed=1.0, steps=8):
    g = sherpa.GenerationConfig(); g.sid = int(sid); g.speed = float(speed); g.num_steps = int(steps); g.extra = {"lang": lang}
    a = tts.generate(text, g); x = np.asarray(a.samples, dtype=np.float32)
    if x.size == 0: raise SystemExit(f"TTS returned empty audio for: {text[:40]}")
    return x, int(a.sample_rate)

def write_wav(path, x, sr):
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()

def speak(lines, outdir, sid=0, lang="ar", speed=1.0, steps=8, gap=1.0, lead=0.3, model_dir=None, threads=2, engine=None):
    """Synthesise each line, join with `gap` seconds of silence, write audio.mp3 + bounds.json. Returns (audio_path, bounds)."""
    os.makedirs(outdir, exist_ok=True); sherpa, tts = engine or load_engine(model_dir, threads)
    parts, bounds, sr, t = [], [], None, lead
    for i, line in enumerate(lines):
        x, r = synth(sherpa, tts, line, sid, lang, speed, steps); sr = sr or r
        if r != sr: raise SystemExit("sample rate changed between sentences")
        bounds.append((round(t, 3), round(t + len(x) / sr, 3))); parts.append(x); t += len(x) / sr + gap
        print(f"  tts {i + 1}/{len(lines)}  {bounds[-1][1] - bounds[-1][0]:.1f}s", flush=True)
    sil = lambda s: np.zeros(int(s * sr), np.float32)
    full = [sil(lead)]
    for k, x in enumerate(parts): full += [x] + ([sil(gap)] if k < len(parts) - 1 else [sil(0.6)])
    wav = os.path.join(outdir, "audio.wav"); write_wav(wav, np.concatenate(full), sr)
    mp3 = os.path.join(outdir, "audio.mp3")
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", mp3])
    json.dump(dict(bounds=bounds, voice=sid, lang=lang), open(os.path.join(outdir, "bounds.json"), "w"))
    return mp3, bounds

def voice_samples(text, outdir, lang="ar", speed=1.0, steps=8, model_dir=None, threads=2, n=10, ids=None):
    os.makedirs(outdir, exist_ok=True); eng = load_engine(model_dir, threads); out = []
    for sid in (ids if ids else range(n)):
        x, sr = synth(*eng, text, sid, lang, speed, steps); p = os.path.join(outdir, f"voice_{sid}.wav"); write_wav(p, x, sr); out.append(p); print("wrote", p, flush=True)
    return out
