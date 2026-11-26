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
- توقيت الجمل حقيقي (من الصمت)؛ **توقيت الكلمات تقديري**. التعرف على الكلام (faster-whisper) والمحاذاة القسرية: مرحلة قادمة.
- لا Motion Blur حقيقي، ولا موسيقى/مؤثرات مولّدة، ولا شخصيات rig، ولا فحص تداخل النصوص آليًا.
- يجب أن يطابق عدد أسطر النص عدد الجمل المنطوقة (الفاصل بين الجمل = أطول الوقفات).
- الخط: يبحث عن DejaVu أو خطوط Android العربية؛ يمكن فرض خط بـ `MOTION_FONT=/path/font.ttf`.
