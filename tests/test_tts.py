import os, sys, json, tempfile
def _stub():
    p = os.environ.get('FAKE_SHERPA')
    if p and p not in sys.path: sys.path.insert(0, p)
def test_speak_bounds_and_audio():
    _stub()
    if 'sherpa_onnx' not in sys.modules:
        try: import sherpa_onnx  # noqa
        except ImportError: return          # real library not installed: skip
    from motion_engine import tts
    d = tempfile.mkdtemp(); md = os.path.join(d, 'm'); os.makedirs(md)
    for f in ('duration_predictor.int8.onnx', 'text_encoder.int8.onnx', 'vector_estimator.int8.onnx', 'vocoder.int8.onnx', 'tts.json', 'unicode_indexer.bin', 'voice.bin'): open(os.path.join(md, f), 'w').write('x')
    mp3, b = tts.speak(['جملة اولى قصيرة', 'جملة ثانية اطول قليلا من الاولى'], os.path.join(d, 'o'), model_dir=md)
    assert os.path.getsize(mp3) > 1000 and len(b) == 2 and b[0][1] < b[1][0] and abs((b[1][0] - b[0][1]) - 1.0) < 1e-2
