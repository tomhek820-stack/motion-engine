import os, sys, tempfile, json, argparse
from motion_engine import speech, cloud
def _args(**k):
    d = dict(project='', text='', title='t', kind='', theme='', voice='', music='', quality='final', brand='', out='out', audio='', tts_model_dir=None); d.update(k); return argparse.Namespace(**d)
def test_split_and_kind():
    txt = "هل تبحث عن طريقة أسرع لصناعة الفيديو؟ في هذا الشرح سنتعلم كيف تنشئ فيديو احترافي من النص فقط، دون أي اشتراك أو مفاتيح، وبخطوات بسيطة جدًا. أولًا اكتب النص، ثم اختر الصوت، ثم شغّل الأمر. ستحصل على فيديو جاهز. جرّبه الآن."
    ls, did = speech.auto_lines([txt]); assert did and 4 <= len(ls) <= 8 and ls[-1] == 'جرّبه الآن.' and all(len(l.split()) <= 22 for l in ls)
    assert speech.auto_lines(['سطر قصير', 'سطر آخر'])[1] is False and speech.auto_lines(['نص طويل ' * 20 + '@@ template=cta'])[1] is False
    assert speech.infer_kind(['خصم 50% اليوم', 'اطلب الآن عرض مجاني']) == 'ad' and speech.infer_kind(['أولا ثبّت الأداة', 'ثم اكتب الأمر خطوة خطوة']) == 'tutorial' and speech.infer_kind(['موضوع عام']) == 'explainer'
    assert len(speech.split_sentences('جملة قصيرة. ' * 40)) <= 14
def test_cloud_text_mode_builds_command(tmp_path=None):
    cwd = os.getcwd(); d = tempfile.mkdtemp(); os.chdir(d)
    try:
        cmd, kind, theme, music = cloud.build(_args(text='هل تعبت من الاشتراكات؟ خصم 50% لفترة محدودة. اطلب الآن عرض مجاني.', title='إعلان 1', brand='قناتي', quality='preview', voice='3'))
        assert kind == 'ad' and theme == 'auto' and music == 'auto' and '--preview' in cmd and '--sfx' in cmd and cmd[cmd.index('--voice') + 1] == '3' and '--tts' in cmd
        sp = cmd[cmd.index('--script') + 1]; assert os.path.exists(sp) and open(sp, encoding='utf-8').read().count('\n') >= 2 and json.load(open(os.path.join(os.path.dirname(sp), 'brand.json'), encoding='utf-8'))['name'] == 'قناتي'
    finally: os.chdir(cwd)
def test_cloud_project_mode_priority():
    cwd = os.getcwd(); d = tempfile.mkdtemp(); os.chdir(d)
    try:
        os.makedirs('projects/p1'); open('projects/p1/script.txt', 'w', encoding='utf-8').write('سطر أول\nسطر ثان\n'); json.dump(dict(kind='tutorial', theme='food', voice=5, music='calm', sfx=False, brand={}), open('projects/p1/project.json', 'w'))
        cmd, kind, theme, music = cloud.build(_args(project='p1')); assert (kind, theme, music) == ('tutorial', 'food', 'calm') and '--sfx' not in cmd and cmd[cmd.index('--voice') + 1] == '5'
        cmd, kind, theme, music = cloud.build(_args(project='p1', kind='ad', voice='2')); assert kind == 'ad' and cmd[cmd.index('--voice') + 1] == '2'
        try: cloud.build(_args(project='nope')); assert False
        except SystemExit: pass
    finally: os.chdir(cwd)
def test_workflow_file_is_safe():
    # text-based checks (PyYAML is not available on Termux)
    w = open('.github/workflows/render.yml', encoding='utf-8').read()
    for key in ('project:', 'text:', 'kind:', 'theme:', 'voice:', 'music:', 'quality:'): assert key in w, key
    i = w.index('- name: Render'); block = w[i:w.index('- name:', i + 10)]; run = block[block.index('run:'):]
    assert '${{' not in run, 'inputs must reach the shell only through env variables'
    assert 'TEXT: ${{ inputs.text }}' in block and 'PROJECT: ${{ inputs.project }}' in block and 'upload-artifact' in w and 'timeout-minutes' in w
    assert w.count('\t') == 0
