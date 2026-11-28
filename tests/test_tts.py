import os, sys, tempfile
def test_speak_bounds_and_audio():
    p = os.environ.get('FAKE_SHERPA')
    if not p: return            # runs only against a stub; never against the real library with dummy model files
    sys.path.insert(0, p)
    from motion_engine import tts
    d = tempfile.mkdtemp(); md = os.path.join(d, 'm'); os.makedirs(md)
    for f in ('duration_predictor.int8.onnx', 'text_encoder.int8.onnx', 'vector_estimator.int8.onnx', 'vocoder.int8.onnx', 'tts.json', 'unicode_indexer.bin', 'voice.bin'): open(os.path.join(md, f), 'w').write('x')
    mp3, b = tts.speak(['جملة اولى قصيرة', 'جملة ثانية اطول قليلا من الاولى'], os.path.join(d, 'o'), model_dir=md)
    assert os.path.getsize(mp3) > 1000 and len(b) == 2 and b[0][1] < b[1][0] and abs((b[1][0] - b[0][1]) - 1.0) < 1e-2
