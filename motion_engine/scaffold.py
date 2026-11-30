"""`python -m motion_engine new NAME --kind ad|explainer|tutorial` -> ready-to-edit project folder."""
import os, json
TEMPLATES = {
 'explainer': """# كل سطر = مشهد. الصيغة: النص المعروض || النص المنطوق (اختياري، بتشكيل) @@ خيار=قيمة ## خيار=قيمة
# الأرقام والمصطلحات اللاتينية تُنطق تلقائيًا؛ استخدم || للكلمات الملتبسة.
هل تواجه مشكلة في موضوع فيديوك؟
الحل ببساطة: ثلاث خطوات واضحة، ابدأ بالأولى، ثم الثانية، ثم الثالثة.
هذه هي الأداة التي نشرحها الآن. @@ media=screen1.png ## frame=phone ## zoom=0.5,0.3,1.8 ## caption=اسم الأداة
اكتب الأمر التالي في الطرفية. @@ cmd=pkg install ffmpeg ## out=✓ Done
وفّرت 80% من الوقت بهذه الطريقة.
اشترك في القناة لتصلك الفيديوهات القادمة.
""",
 'ad': """# إعلان: جمل قصيرة، رقم واحد قوي، دعوة لإجراء في النهاية.
هل تبحث عن حل أسرع وأرخص؟
قدّمنا لك أداة تغيّر طريقة عملك.
خصم 50% لفترة محدودة. @@ template=offer
ميزة أولى، وميزة ثانية، وميزة ثالثة، وكلها مجانية.
اطلب الآن قبل انتهاء العرض.
""",
 'tutorial': """# درس: خطوات مرتبة، أوامر في الطرفية، نتيجة في النهاية.
في هذا الدرس سنتعلم شيئًا مفيدًا خطوة بخطوة.
أولًا نثبّت الأدوات المطلوبة. @@ cmd=pkg install python ffmpeg ## out=✓ Done
ثم نشغّل الأمر الرئيسي. @@ cmd=python3 main.py ## out=✓ finished
وهكذا نحصل على النتيجة المطلوبة.
إلى اللقاء في الدرس القادم.
""",
}
def create(name, kind='explainer', root='projects'):
    d = os.path.join(root, name)
    if os.path.exists(d): raise SystemExit(f"{d} already exists")
    os.makedirs(d); open(os.path.join(d, 'script.txt'), 'w', encoding='utf-8').write(TEMPLATES[kind])
    json.dump({"name": "اسم قناتك", "handle": "@your_handle", "colors": {"accent": "#00E5FF", "accent2": "#1E90FF"}, "sting": False}, open(os.path.join(d, 'brand.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'run.sh'), 'w').write(f'''#!/usr/bin/env bash
# ./run.sh          -> fast preview (half resolution)
# ./run.sh final    -> full 1080x1920 render
cd "$(dirname "$0")/../.."
FLAG="--preview"; [ "${{1:-}}" = "final" ] && FLAG=""
python3 -m motion_engine run --script {d}/script.txt --tts supertonic --voice 0 --theme auto --kind {kind} --music auto --sfx --out out_{name} $FLAG --jobs "$(nproc)"
[ -f out_{name}/video.mp4 ] && cp out_{name}/video.mp4 /sdcard/Download/{name}.mp4 2>/dev/null && echo "copied to Download/{name}.mp4"
''')
    os.chmod(os.path.join(d, 'run.sh'), 0o755)
    return d
