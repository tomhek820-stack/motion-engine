# Motion Engine (v0.1)

محرك موشن جرافيك مجاني بلا أي مفتاح API: `ملف صوت + نص (سطر لكل جملة)` ← فيديو عمودي 1080×1920 / 30fps بترجمة عربية RTL متزامنة.
Python + OpenCV + Pillow(raqm) + FFmpeg فقط.

## التشغيل
```bash
python examples/make_demo_audio.py projects/demo/audio.mp3        # صوت تجريبي (نغمات، ليس كلامًا)
python -m motion_engine run --audio projects/demo/audio.mp3 --script projects/demo/script.txt \
       --theme auto --topic "موضوع الفيديو" --brand "اسم القناة" --out out --preview --jobs 2
python -m motion_engine plan ...      # يولّد out/storyboard.json لتعدله يدويًا
python -m motion_engine render --plan out/storyboard.json --audio a.mp3 --out out/video.mp4
python -m motion_engine render --plan out/storyboard.json --frames 3 8 12   # لقطات اختبار
python -m motion_engine verify out/video.mp4 a.mp3
```
المخرجات: `video.mp4`, `subtitles.srt`, `transcript.txt`, `storyboard.json`, `report.md`.

## ما الذي ينفّذه v0.1 فعليًا
- ثيمات (8 + توليد تلقائي من الموضوع)، 15 أيقونة متجهية، 8 قوالب مشاهد (hero_icon, stat, steps, compare, list, flow, data_bars, cta)، 3 انتقالات، 4 حركات كاميرا.
- Planner محلي بلا LLM: يقسّم الصوت إلى جمل بأطول الوقفات، ويختار القالب بالقواعد، ويوزّع الكلمات زمنيًا.
- رندر حتمي ومتوازي (`--jobs`) وبوابات فحص `verify`.

## القيود المعروفة (غير منفّذ بعد)
- بدون ASR: توقيت الجمل حقيقي (من الصمت) و**توقيت الكلمات تقديري**. مع ASR (انظر أدناه) يصبح توقيت الكلمات من التعرف على الكلام بعد مطابقته مع نصك.
- لا Motion Blur حقيقي، ولا موسيقى/مؤثرات مولّدة، ولا شخصيات rig، ولا فحص تداخل النصوص آليًا.
- يجب أن يطابق عدد أسطر النص عدد الجمل المنطوقة (الفاصل بين الجمل = أطول الوقفات).
- الخط: يبحث عن DejaVu أو خطوط Android العربية؛ يمكن فرض خط بـ `MOTION_FONT=/path/font.ttf`.

## توقيت الكلمات الدقيق (ASR) — v0.2
```bash
# على GitHub Actions: شغّل render-video مع asr=true (يثبّت faster-whisper تلقائيًا)
# محليًا إن كان faster-whisper مثبتًا:
python -m motion_engine run --audio a.mp3 --script s.txt --asr faster-whisper --asr-model small --lang ar --out out
# أو من أي أداة تعرّف تنتج كلمات وتوقيتها (JSON: [{"w":..,"s":..,"e":..}] أو مخرجات whisper):
python -m motion_engine run --audio a.mp3 --script s.txt --asr-json words.json --out out
```
تُطابَق كلمات ASR مع نصك بمحاذاة تسلسلية تتسامح مع الأخطاء الإملائية والكلمات الساقطة، وتُستكمل الكلمات غير المسموعة بالاستيفاء. إن طابق أقل من 50% من الكلمات يعود تلقائيًا إلى توقيت الصمت مع تحذير. يُكتب `asr_diff.txt` بالكلمات التي لم تُسمع أو سُمعت مختلفة لمراجعتها، ويُذكر مصدر التوقيت في `report.md`.
**غير مجرَّب:** المحرك faster-whisper نفسه لم يُشغَّل في بيئة التطوير (لا إنترنت)؛ المطابقة اختُبرت بمخرجات محاكاة. جودة ASR للهجات العامية متفاوتة، فراجع `asr_diff.txt`.

## صوت عربي محلي بلا مفاتيح: Supertonic 3 (v0.3)
يولّد المحرك التعليق الصوتي بنفسه عبر Supertonic 3 على sherpa-onnx (10 أصوات: F1–F5 وM1–M5؛ العربية مدعومة).
```bash
pip install sherpa-onnx            # على Termux يلزم إصدار >= 1.13.8 (حسب ما ذُكر لي؛ لم أتحقق منه)
python -m motion_engine voice-samples --out voices        # 10 عينات (voice_0..voice_9.wav) لتختار منها
python -m motion_engine run --script s.txt --tts supertonic --voice 3 --theme auto --brand "NAME" --out out --jobs 4
python -m motion_engine speak --script s.txt --voice 3 --out out_tts   # صوت فقط
```
يُنتج الصوت جملةً جملة بفاصل ثانية، فتُعرف حدود الجمل بدقة. أول تشغيل ينزّل النموذج (~300MB) إلى `~/.cache/motion_engine`.
**غير مجرَّب على المكتبة الحقيقية:** كُتبت الواجهة وفق وثائق sherpa-onnx واختُبر المنطق بمحاكٍ فقط. إن اختلفت أسماء حقول `OfflineTtsSupertonicModelConfig` سيطبع الخطأ الحقول المتاحة. ترتيب الأصوات (أي رقم = أي صوت) غير موثّق لدي، فاستمع للعينات.

## v0.4 — طبقة رسم احترافية
- **الرسم:** أقنعة مضادة للتعرّج، تدرجات، ظلال ناعمة، بطاقات زجاجية (Glassmorphism)، توهّج، حبيبات وVignette.
- **خلفيات متحركة** إجرائية: aurora، mesh، rays، waves، bokeh (يحددها الثيم).
- **أيقونات SVG:** محرك SVG مدمج + 73 أيقونة جاهزة بنمط Lucide؛ و`python -m motion_engine assets` ينزّل مجموعة Lucide الكاملة (1500+) وخطوط Tajawal/Almarai (يلزم إنترنت مرة واحدة).
- **قوالب:** hook, grid, steps, stat, compare, list, flow, chart, quote, offer, cta + كتابة حركية كلمة بكلمة مع تمييز الكلمات المفتاحية.
- **أنواع الفيديو:** `--kind explainer|ad|tutorial` يغيّر اختيار المشاهد والانتقالات (whip/zoom/slide/flash).
- **النص المنطوق للنطق الصحيح:** سطر النص = `النص المعروض || النص المنطوق (اختياري بتشكيل)`. بدون `||` يُشتق النطق تلقائيًا: الأرقام ← كلمات عربية، `%` ← بالمئة، المصطلحات اللاتينية ← نطق عربي (GitHub ← جِيت هَبْ). قاموس إضافي: `--lexicon pronounce.json` (كلمة ← صيغتها المنطوقة المشكّلة). راجع الناتج بـ `python -m motion_engine speech --script s.txt`.
**قيود:** التشكيل التلقائي للكلمات العربية العادية غير موجود (لا نموذج تشكيل)، فاكتب الأسطر الملتبسة بعد `||`. الأرقام تُنطق بصيغة محايدة ولا تراعي تأنيث المعدود.

## v0.5 — وسائط حقيقية وطرفية وهوية وصوت
**صيغة سطر النص:** `النص المعروض [|| النص المنطوق] [@@ مفتاح=قيمة ## مفتاح=قيمة]`
| الخيار | الأثر |
|---|---|
| `media=app.png` أو `rec.mp4` | لقطة شاشة/تسجيل داخل إطار (`frame=phone|laptop|glass`)، `zoom=cx,cy,scale` (تكبير على نقطة)، `callout=x,y,w,h` (إطار تمييز، قيم 0..1)، `caption=عنوان` |
| `cmd=...` / `out=...` (متكرران بالترتيب) | مشهد طرفية يُكتب أمامك مع تلوين الأوامر |
| `flow=أ>ب>ج` | مخطط بعناوينك |
| `chart=يناير:12,فبراير:25` | رسم بياني بأرقامك وعناوينك |
| `template=` `icons=` `tag=` `transition=` `camera=` `num=` | تحكم يدوي في المشهد |
مسارات الوسائط نسبية لمجلد النص. جرّب: `python examples/make_demo_media.py projects/pro_demo` ثم شغّل المشروع (انظر الأمر في آخر التحديث).

**ملف الهوية `brand.json`** (يُكتشف تلقائيًا بجانب النص أو `--brand-kit`): `name, handle, logo, font, colors{accent,accent2,bg,panel}`.

**الصوت:** `--music auto|calm|tech|upbeat` موسيقى تُولَّد برمجيًا وتنخفض تحت الكلام (sidechain)، `--sfx` مؤثرات whoosh/ding/riser عند الانتقالات، ثم ضبط المستوى إلى -16 LUFS. الافتراضي بلا موسيقى (لا يُعدَّل صوتك). يتحقق `verify` من بقاء الصوت (ارتباط) ومن مستوى الجهارة.
**قيود:** الموسيقى والمؤثرات مولّدة بالأرقام وتحققتُ منها تقنيًا (طيف، خفض، جهارة) دون سماعها، فاحكم عليها بأذنك. تسجيلات الشاشة تُقرأ بـ OpenCV (قد تتأخر قليلًا عند القفز في الزمن).

## v0.6
- `python -m motion_engine new اسم --kind explainer|ad|tutorial` ينشئ مجلد مشروع جاهزًا (`script.txt` بأمثلة الصيغة، `brand.json`، `run.sh`). ثم `bash projects/اسم/run.sh` (معاينة) أو `bash projects/اسم/run.sh final` (دقة كاملة) وينسخ الناتج إلى مجلد التنزيل.
- **تقديم الشعار (sting)** في أول ثانية ونصف عند وجود شعار في `brand.json` (يُعطَّل بـ `"sting": false`).
- يطبع الرندر تقدّمه كل 15 ثانية مع الوقت المتبقي.

## v0.7 — واجهة ويب محلية (Termux)
```bash
python3 -m motion_engine ui          # ثم افتح  http://127.0.0.1:8765  في متصفح الهاتف
```
صفحة عربية بأربع تبويبات: **النص** (محرر + قوالب مشاهد جاهزة + معاينة النطق)، **الوسائط** (رفع صور/لقطات/فيديو/صوت/شعار)، **الإعدادات** (نوع الفيديو، الثيم، الصوت وتجربته، الموسيقى، الهوية)، **توليد** (معاينة سريعة أو دقة كاملة، شريط تقدّم، تشغيل الفيديو، تنزيله أو نسخه إلى مجلد التنزيل).
الأمان: يستمع على 127.0.0.1 فقط، ويحتاج كل طلب إلى رمز عشوائي جديد في كل تشغيل، ويرفض الأسماء الغريبة ومسارات الخروج وأنواع الملفات غير المدعومة. لا تستخدم `--host 0.0.0.0` إلا على شبكة تثق بها.
اختُبر الخادم وسلوك الصفحة (JavaScript) آليًا مع مشروع كامل وتوليد حقيقي؛ **لم يُفحص التنسيق البصري في متصفح فعلي**.
