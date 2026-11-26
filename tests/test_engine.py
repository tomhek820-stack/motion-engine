import math
from motion_engine import core, themes, planner
def test_easing_bounds():
    for f in (core.ease, core.eo, core.spring):
        assert abs(f(0)) < 1e-6 and abs(f(1) - 1) < 5e-3
    assert core.eback(1) == 1
def test_theme_and_bg():
    core.set_theme(themes.pick('tech')); bg = core.make_bg(); assert bg.shape == (1920, 1080, 3)
def test_auto_theme_deterministic():
    assert themes.pick('auto', 'xyz-topic') == themes.pick('auto', 'xyz-topic')
def test_arabic_sprite():
    s = core.sprite('مرحبا بالعالم', 56); assert s.shape[1] > 100
def test_sentence_segmentation():
    speech = [(0, 1), (1.3, 2), (3.2, 4), (4.3, 5), (6.5, 7)]
    g = planner.segment_sentences(speech, 3); assert [len(x) for x in g] == [2, 2, 1]
def test_word_assignment_covers_all():
    words = 'a bb ccc dddd eeeee ffffff'.split(); ch = [(0, 1), (1.2, 2.5), (3, 4)]
    cuts = planner.assign_words(words, ch); assert cuts[0] == 0 and cuts[-1] == len(words) and cuts == sorted(cuts)
    wl = planner.words_timing(words, ch); assert len(wl) == len(words) and all(w['e'] >= w['s'] for w in wl)
def test_num_and_icons():
    assert planner.num_in('وفر ٨٠ بالمئة') == 80.0
    assert 'mic' in planner.icons_for('سجل صوتك')
