"""Generates a synthetic 'speech-like' demo narration (tone bursts with pauses) -> demo.wav -> mp3 via ffmpeg.
Pipeline test only: it contains no real speech. Usage: python examples/make_demo_audio.py projects/demo/audio.mp3"""
import sys, os, tempfile, wave, subprocess, numpy as np
SR = 24000; rng = np.random.default_rng(3)
SENTS = [[1.3, 1.5], [1.2, 1.1, 1.7], [1.0, 1.3, 1.6], [1.4, 1.5], [1.2, 1.4, 1.5], [1.3, 1.6]]
out = [np.zeros(int(.25 * SR))]
for si, chunks in enumerate(SENTS):
    for ci, d in enumerate(chunks):
        t = np.arange(int(d * SR)) / SR; f0 = 150 + 25 * rng.random()
        sig = (np.sin(2 * np.pi * f0 * t) + .5 * np.sin(2 * np.pi * 2 * f0 * t)) * (.55 + .45 * np.sin(2 * np.pi * 4.2 * t)) * .35
        env = np.minimum(1, np.minimum(t, d - t) / .03); out.append(sig * env); out.append(np.zeros(int((.32 if ci < len(chunks) - 1 else 1.0) * SR)))
a = np.concatenate(out); pcm = (np.clip(a, -1, 1) * 32767).astype('<i2')
WAV = os.path.join(tempfile.gettempdir(), 'demo_narration.wav'); w = wave.open(WAV, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
subprocess.check_call(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', WAV, '-b:a', '64k', sys.argv[1] if len(sys.argv) > 1 else 'audio.mp3'])
print('wrote', sys.argv[1] if len(sys.argv) > 1 else 'audio.mp3')
