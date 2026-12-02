INDEX = r'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#05070C"><title>Motion Engine</title>
<style>
:root{--bg:#05070C;--panel:#0d1424;--panel2:#111b30;--line:#1d2a47;--tx:#eaf2ff;--mut:#8ea2c4;--ac:#00E5FF;--ac2:#1E90FF;--ok:#3ddc97;--bad:#ff5a6a;--warn:#ffc24a}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:var(--tx);font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Arabic",Tahoma,sans-serif;font-size:16px;line-height:1.55}
body{padding:0 0 calc(86px + env(safe-area-inset-bottom));background:radial-gradient(1200px 600px at 50% -10%,#0c2a4a 0,#05070C 60%) fixed}
header{position:sticky;top:0;z-index:20;background:rgba(5,7,12,.86);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);padding:calc(10px + env(safe-area-inset-top)) 14px 10px}
.brand{display:flex;align-items:center;gap:10px;margin-bottom:8px}.dot{width:12px;height:12px;border-radius:50%;background:linear-gradient(135deg,var(--ac),var(--ac2));box-shadow:0 0 12px var(--ac)}
.brand b{font-size:18px}.brand small{color:var(--mut);margin-inline-start:auto}
.row{display:flex;gap:8px;align-items:center}.row>*{min-width:0}.grow{flex:1}
main{padding:14px;max-width:760px;margin:0 auto}.page{display:none}.page.on{display:block}
.card{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:18px;padding:14px;margin-bottom:14px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.card h3{margin:0 0 10px;font-size:16px;color:var(--ac)}
label{display:block;color:var(--mut);font-size:13px;margin:10px 0 4px}
input,select,textarea,button{font:inherit;color:var(--tx)}
input[type=text],input[type=number],select,textarea{width:100%;background:#0a1120;border:1px solid var(--line);border-radius:12px;padding:12px;outline:none}
input:focus,select:focus,textarea:focus{border-color:var(--ac)}
textarea{min-height:300px;resize:vertical;font-size:17px;line-height:1.8}
input[type=range]{width:100%;accent-color:var(--ac)}input[type=color]{width:100%;height:46px;border-radius:12px;border:1px solid var(--line);background:#0a1120;padding:3px}
button{border:0;border-radius:14px;padding:12px 16px;background:#16233f;border:1px solid var(--line);cursor:pointer;min-height:46px}
button.pri{background:linear-gradient(135deg,var(--ac),var(--ac2));color:#021018;font-weight:700;border:0}
button.big{width:100%;min-height:58px;font-size:18px}button.dng{background:#3a1520;border-color:#6b2433;color:#ffb3bd}button:disabled{opacity:.5}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.chip{padding:8px 12px;min-height:38px;font-size:14px;border-radius:999px}
.hint{background:#0a1a2e;border:1px dashed #27456f;border-radius:12px;padding:10px 12px;color:#a9c3e6;font-size:13px;margin-top:10px;white-space:pre-line}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}.fcard{background:#0a1120;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.thumb{height:110px;display:flex;align-items:center;justify-content:center;background:#060b16;font-size:34px}.thumb img,.thumb video{width:100%;height:100%;object-fit:cover}
.fname{padding:6px 8px;font-size:12px;word-break:break-all;color:var(--mut)}.facts{display:flex;gap:6px;padding:0 8px 8px}.facts button{flex:1;min-height:36px;padding:6px;font-size:13px}
.drop{border:2px dashed #2b4a7a;border-radius:16px;padding:22px;text-align:center;color:var(--mut);background:#08101e}
.bar{height:14px;background:#0a1120;border-radius:999px;border:1px solid var(--line);overflow:hidden}.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--ac2),var(--ac));transition:width .5s}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{border-bottom:1px solid var(--line);padding:8px 6px;vertical-align:top;text-align:start}th{color:var(--mut);font-weight:600}
.tag{display:inline-block;font-size:11px;padding:1px 8px;border-radius:999px;background:#12304f;color:#9fd0ff;margin-inline-start:4px}.tag.m{background:#2a2a12;color:#ffe08a}
.pass{color:var(--ok)}.fail{color:var(--bad)}pre{background:#060b16;border:1px solid var(--line);border-radius:12px;padding:10px;max-height:260px;overflow:auto;font-size:12px;direction:ltr;text-align:left;white-space:pre-wrap;word-break:break-all}
nav{position:fixed;inset-inline:0;bottom:0;z-index:30;display:flex;background:rgba(8,13,24,.94);backdrop-filter:blur(12px);border-top:1px solid var(--line);padding-bottom:env(safe-area-inset-bottom)}
nav button{flex:1;border-radius:0;border:0;background:transparent;min-height:64px;color:var(--mut);font-size:13px;display:flex;flex-direction:column;gap:2px;align-items:center;justify-content:center}
nav button.on{color:var(--ac)}nav button span{font-size:22px;line-height:1}
.toast{position:fixed;inset-inline:14px;bottom:calc(84px + env(safe-area-inset-bottom));z-index:40;background:#10243f;border:1px solid #2b4a7a;border-radius:14px;padding:12px 14px;display:none}
video.result{width:100%;border-radius:14px;background:#000;max-height:70vh}.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}.mut{color:var(--mut);font-size:13px}.sw{display:flex;align-items:center;gap:10px;margin-top:10px}.sw input{width:22px;height:22px;accent-color:var(--ac)}
</style></head><body>
<header>
 <div class="brand"><div class="dot"></div><b>Motion Engine</b><small>v__VERSION__ <span id="saved"></span></small></div>
 <div class="row"><select id="projSel" class="grow"></select><button id="newBtn" class="pri">+ مشروع</button></div>
</header>
<main>
<section id="p-script" class="page on">
 <div class="card"><h3>✍️ نص الفيديو</h3>
  <div class="mut">سطر واحد = مشهد واحد. اكتب جملًا قصيرة.</div>
  <textarea id="script" placeholder="هل تعبت من ...؟&#10;الحل ببساطة: خطوة أولى، ثم ثانية، ثم ثالثة.&#10;اشترك الآن."></textarea>
  <div class="chips">
   <button class="chip" data-snip="hook">+ مقدمة</button><button class="chip" data-snip="shot">+ لقطة شاشة</button><button class="chip" data-snip="term">+ طرفية</button>
   <button class="chip" data-snip="flow">+ مخطط</button><button class="chip" data-snip="chart">+ رسم بياني</button><button class="chip" data-snip="offer">+ عرض/خصم</button><button class="chip" data-snip="cta">+ ختام</button>
  </div>
  <div class="hint">الصيغة:  النص المعروض || النص المنطوق (اختياري، بتشكيل) @@ خيار=قيمة ## خيار=قيمة
الأرقام (80%) والمصطلحات (GitHub) تُنطق تلقائيًا. استخدم || فقط للكلمات الملتبسة.
الخيارات: media=ملف  frame=phone|laptop  zoom=0.5,0.3,1.8  caption=…  cmd=…  out=…  flow=أ>ب>ج  chart=يناير:12,فبراير:25  template=…</div>
 </div>
 <div class="card"><h3>👂 معاينة النطق</h3><div class="mut">يُظهر ما سيُقرأ فعلًا بالصوت قبل التوليد.</div>
  <div class="row" style="margin-top:10px"><button id="lintBtn" class="grow">معاينة النطق</button><button id="saveBtn" class="grow">💾 حفظ</button></div><div id="lint" style="margin-top:10px"></div></div>
</section>

<section id="p-media" class="page">
 <div class="card"><h3>🖼️ الوسائط</h3>
  <div class="drop" id="drop">اضغط لاختيار صور / لقطات شاشة / فيديو قصير / تسجيل صوتي / شعار<br><small>png jpg webp mp4 mov webm mp3 wav m4a</small>
   <input id="file" type="file" multiple accept="image/*,video/*,audio/*,.ttf,.otf" style="display:none"></div>
  <div class="bar" style="margin-top:10px;display:none" id="upbar"><i id="upfill"></i></div><div id="upmsg" class="mut"></div>
 </div>
 <div class="card"><h3>الملفات</h3><div id="files" class="grid"></div><div id="nofiles" class="mut">لا توجد ملفات بعد.</div></div>
</section>

<section id="p-set" class="page">
 <div class="card"><h3>🎨 النمط</h3>
  <label>نوع الفيديو</label><select id="kind"><option value="auto">تلقائي (حسب النص)</option><option value="explainer">شرح</option><option value="ad">إعلان</option><option value="tutorial">درس</option></select>
  <label>الثيم (ألوان وخلفية)</label><select id="theme"></select>
  <button id="autoAll" class="big" style="margin-top:12px">🪄 اختيار تلقائي لكل شيء</button><div class="mut" style="margin-top:6px">يضبط النوع والثيم والموسيقى والمؤثرات تلقائيًا من نصك.</div></div>
 <div class="card"><h3>🎙️ الصوت</h3>
  <label>مصدر الصوت</label><select id="source"><option value="tts">توليد بصوت عربي (Supertonic)</option><option value="file">ملف صوتي مرفوع (صوتي أنا)</option></select>
  <div id="ttsBox"><label>الصوت (0–9)</label><div class="row"><select id="voice" class="grow"></select><button id="voiceTry">▶ جرّب</button></div>
   <audio id="voiceAudio" controls style="width:100%;margin-top:8px;display:none"></audio><div id="voiceMsg" class="mut"></div>
   <label>السرعة: <b id="speedV">1.0</b></label><input id="speed" type="range" min="0.8" max="1.3" step="0.05" value="1"></div>
  <div id="fileBox" style="display:none"><label>الملف الصوتي</label><select id="audio_file"></select></div>
  <label>موسيقى خلفية</label><select id="music"><option value="none">بدون</option><option value="auto">تلقائي حسب الثيم</option><option value="calm">هادئة</option><option value="tech">تقنية</option><option value="upbeat">حماسية</option></select>
  <div class="sw"><input id="sfx" type="checkbox"><label style="margin:0">مؤثرات صوتية عند الانتقالات</label></div></div>
 <div class="card"><h3>🏷️ الهوية</h3>
  <label>اسم القناة</label><input type="text" id="bname"><label>الحساب (@)</label><input type="text" id="bhandle" dir="ltr" placeholder="@channel">
  <div class="two"><div><label>اللون الأساسي</label><input type="color" id="bac" value="#00e5ff"></div><div><label>اللون الثانوي</label><input type="color" id="bac2" value="#1e90ff"></div></div>
  <div class="sw"><input id="bcolors" type="checkbox"><label style="margin:0">استخدام ألواني بدل ألوان الثيم</label></div>
  <label>الشعار (من الصور المرفوعة)</label><select id="blogo"></select>
  <div class="sw"><input id="bsting" type="checkbox"><label style="margin:0">ظهور الشعار في أول ثانية</label></div></div>
</section>

<section id="p-run" class="page">
 <div class="card"><h3>🎬 التوليد</h3>
  <div class="two"><label class="sw" style="margin:0"><input type="radio" name="q" value="prev" checked>معاينة سريعة</label><label class="sw" style="margin:0"><input type="radio" name="q" value="final">دقة كاملة 1080×1920</label></div>
  <div class="mut" style="margin:8px 0">المعاينة أسرع بكثير؛ جرّبها أولًا ثم أنتج النسخة النهائية.</div>
  <button id="runBtn" class="pri big">▶ ابدأ التوليد</button>
  <div id="jobBox" style="display:none;margin-top:14px"><div class="row"><b id="stage" class="grow"></b><span class="mut" id="eta"></span></div><div class="bar" style="margin:8px 0"><i id="pfill"></i></div>
   <div class="row"><button id="stopBtn" class="dng grow">إيقاف</button><button id="logBtn" class="grow">السجل</button></div><pre id="log" style="display:none"></pre><div id="checks"></div></div>
 </div>
 <div class="card" id="resCard" style="display:none"><h3>✅ الناتج</h3><video id="vid" class="result" controls playsinline preload="metadata"></video>
  <div class="row" style="margin-top:10px"><a id="dl" download class="grow"><button class="grow pri" style="width:100%">⬇ تنزيل</button></a><button id="exportBtn" class="grow">📁 نسخ إلى التنزيلات</button></div><div id="exmsg" class="mut" style="margin-top:6px"></div></div>
 <div class="card"><h3>☁️ GitHub</h3>
  <div id="gitInfo" class="mut">جارٍ الفحص…</div>
  <div id="gitWarn" class="hint" style="display:none;margin:10px 0"></div>
  <button id="pushBtn" class="big" style="margin-top:10px">⬆ رفع المشروع إلى GitHub</button>
  <div class="two" style="margin-top:10px"><button id="cloudBtn" class="pri">☁ توليد على GitHub</button><button id="cloudRefresh">🔄 حالة التشغيل</button></div>
  <div id="cloudInfo" class="mut" style="margin-top:8px"></div>
  <button id="cloudDl" class="big" style="display:none;margin-top:8px">⬇ جلب الفيديو من GitHub</button>
  <video id="cvid" class="result" controls playsinline preload="metadata" style="display:none;margin-top:10px"></video>
  <button id="privBtn" class="dng" style="display:none;margin-top:10px;width:100%">🔒 جعل المستودع خاصًا</button>
 </div>
</section>
</main>
<div class="toast" id="toast"></div>
<nav><button data-p="script" class="on"><span>✍️</span>النص</button><button data-p="media"><span>🖼️</span>الوسائط</button><button data-p="set"><span>⚙️</span>الإعدادات</button><button data-p="run"><span>🎬</span>توليد</button></nav>
<script>
const T='__TOKEN__';const $=id=>document.getElementById(id);let S={name:null,files:[],info:{}};let saveT=null,pollT=null;
const THEME_AR={tech:'تقنية',finance:'مال وأعمال',health:'صحة',edu:'تعليم',food:'طعام',sport:'رياضة',travel:'سفر',calm:'هادئ',auto:'تلقائي من الموضوع'};
async function api(p,o={}){o.headers=Object.assign({'X-Token':T},o.headers||{});const r=await fetch(p,o);let j={};try{j=await r.json()}catch(e){}if(!r.ok)throw new Error(j.error||('خطأ '+r.status));return j}
const post=(p,b)=>api(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b||{})});
const fu=f=>'/files/'+encodeURIComponent(S.name)+'/'+encodeURIComponent(f)+'?t='+T;
function toast(m,ms=2600){const t=$('toast');t.textContent=m;t.style.display='block';clearTimeout(t._h);t._h=setTimeout(()=>t.style.display='none',ms)}
function show(p){document.querySelectorAll('.page').forEach(e=>e.classList.toggle('on',e.id==='p-'+p));document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.p===p));window.scrollTo(0,0)}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>show(b.dataset.p));
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function collect(){return{name:S.name,script:$('script').value,settings:{kind:$('kind').value,theme:$('theme').value,source:$('source').value,audio_file:$('audio_file').value,voice:+$('voice').value,speed:+$('speed').value,music:$('music').value,sfx:$('sfx').checked,
 brand:{name:$('bname').value,handle:$('bhandle').value,accent:$('bcolors').checked?$('bac').value:'',accent2:$('bcolors').checked?$('bac2').value:'',logo:$('blogo').value,sting:$('bsting').checked}}}}
async function save(quiet){if(!S.name)return;try{await post('/api/project',collect());$('saved').textContent='✓ محفوظ';setTimeout(()=>$('saved').textContent='',1800);if(!quiet)toast('تم الحفظ')}catch(e){toast(e.message)}}
function autosave(){clearTimeout(saveT);saveT=setTimeout(()=>save(true),800)}
function fillSelect(id,opts,val,empty){const s=$(id);s.innerHTML='';if(empty){const o=document.createElement('option');o.value='';o.textContent=empty;s.appendChild(o)}opts.forEach(([v,t])=>{const o=document.createElement('option');o.value=v;o.textContent=t;s.appendChild(o)});s.value=val==null?'':val}
function applyUI(){const st=S.settings;$('kind').value=st.kind;$('theme').value=st.theme;$('source').value=st.source;$('voice').value=st.voice;$('speed').value=st.speed;$('speedV').textContent=(+st.speed).toFixed(2);$('music').value=st.music;$('sfx').checked=!!st.sfx;
 $('bname').value=st.brand.name||'';$('bhandle').value=st.brand.handle||'';$('bcolors').checked=!!st.brand.accent;if(st.brand.accent)$('bac').value=st.brand.accent;if(st.brand.accent2)$('bac2').value=st.brand.accent2;$('bsting').checked=st.brand.sting!==false;srcUI();renderFiles()}
function srcUI(){const f=$('source').value==='file';$('ttsBox').style.display=f?'none':'block';$('fileBox').style.display=f?'block':'none'}
function renderFiles(){const box=$('files');box.innerHTML='';const files=S.files;$('nofiles').style.display=files.length?'none':'block';
 files.forEach(f=>{const d=document.createElement('div');d.className='fcard';let th='<div class="thumb">📄</div>';if(f.kind==='image')th='<div class="thumb"><img loading="lazy" src="'+fu(f.name)+'"></div>';else if(f.kind==='video')th='<div class="thumb"><video muted preload="metadata" src="'+fu(f.name)+'#t=0.5"></video></div>';else if(f.kind==='audio')th='<div class="thumb">🎧</div>';
  d.innerHTML=th+'<div class="fname">'+esc(f.name)+'<br>'+(f.size/1024/1024).toFixed(1)+' MB</div><div class="facts">'+((f.kind==='image'||f.kind==='video')?'<button data-ins="'+esc(f.name)+'">إدراج</button>':'')+'<button class="dng" data-del="'+esc(f.name)+'">حذف</button></div>';box.appendChild(d)});
 const imgs=files.filter(f=>f.kind==='image').map(f=>[f.name,f.name]),auds=files.filter(f=>f.kind==='audio').map(f=>[f.name,f.name]);
 fillSelect('blogo',imgs,S.settings.brand.logo,'— بدون —');fillSelect('audio_file',auds,S.settings.audio_file,'— اختر —')}
$('files').onclick=async e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.ins){addLine('وصف المشهد هنا. @@ media='+b.dataset.ins+' ## frame=phone ## zoom=0.5,0.4,1.5 ## caption=عنوان');show('script')}
 if(b.dataset.del&&confirm('حذف '+b.dataset.del+'؟')){const j=await api('/api/file?name='+encodeURIComponent(S.name)+'&file='+encodeURIComponent(b.dataset.del),{method:'DELETE'});S.files=j.files;renderFiles()}}
function addLine(t){const s=$('script');s.value=(s.value.replace(/\s+$/,'')+'\n'+t+'\n').replace(/^\n/,'');autosave();s.scrollTop=s.scrollHeight}
const SNIP={hook:'هل تواجه مشكلة؟ @@ template=hook',shot:'وصف المشهد هنا. @@ media=اسم_الملف.png ## frame=phone ## zoom=0.5,0.4,1.5 ## caption=عنوان',term:'اكتب الأمر التالي. @@ cmd=pkg install ffmpeg ## out=✓ Done',flow:'هكذا تعمل الخطوات. @@ flow=اكتب النص>اختر الصوت>انشر الفيديو',chart:'ونتائج الأشهر الأخيرة. @@ chart=يناير:12,فبراير:25,مارس:41',offer:'خصم 50% لفترة محدودة. @@ template=offer',cta:'اشترك الآن وابدأ. @@ template=cta'};
document.querySelectorAll('[data-snip]').forEach(b=>b.onclick=()=>addLine(SNIP[b.dataset.snip]));
$('drop').onclick=()=>$('file').click();
$('file').onchange=async()=>{const fs=[...$('file').files];if(!fs.length)return;if(!S.name){toast('أنشئ مشروعًا أولًا');return}await save(true);$('upbar').style.display='block';
 for(let i=0;i<fs.length;i++){const f=fs[i];await new Promise(res=>{const x=new XMLHttpRequest();x.open('POST','/api/upload?name='+encodeURIComponent(S.name)+'&file='+encodeURIComponent(f.name));x.setRequestHeader('X-Token',T);
  x.upload.onprogress=e=>{if(e.lengthComputable){$('upfill').style.width=(100*e.loaded/e.total)+'%';$('upmsg').textContent='رفع '+(i+1)+'/'+fs.length+': '+f.name}};
  x.onload=()=>{try{const j=JSON.parse(x.responseText);if(x.status===200){S.files=j.files}else toast(j.error||'فشل الرفع')}catch(e){toast('فشل الرفع')}res()};x.onerror=()=>{toast('فشل الرفع');res()};x.send(f)})}
 $('upbar').style.display='none';$('upmsg').textContent='تم رفع '+fs.length+' ملف';$('file').value='';renderFiles();await save(true)};
$('saveBtn').onclick=()=>save(false);
$('lintBtn').onclick=async()=>{await save(true);const j=await api('/api/lint?name='+encodeURIComponent(S.name));if(!j.length){$('lint').innerHTML='<div class="mut">لا توجد أسطر.</div>';return}
 $('lint').innerHTML='<table><tr><th>#</th><th>المعروض</th><th>المنطوق</th></tr>'+j.map((r,i)=>'<tr><td>'+(i+1)+'</td><td>'+esc(r.display)+(r.opts.length?'<br><span class="mut">'+esc(r.opts.join(' · '))+'</span>':'')+'</td><td>'+esc(r.speech)+' <span class="tag'+(r.auto?'':' m')+'">'+(r.auto?'تلقائي':'يدوي')+'</span>'+r.notes.map(n=>'<br><span class="fail">⚠ '+esc(n)+'</span>').join('')+'</td></tr>').join('')+'</table>'};
['kind','theme','music','audio_file','blogo','bname','bhandle','bac','bac2','bcolors','bsting','sfx','voice'].forEach(id=>$(id).addEventListener('input',autosave));$('source').addEventListener('input',()=>{srcUI();autosave()});
$('speed').addEventListener('input',()=>{$('speedV').textContent=(+$('speed').value).toFixed(2);autosave()});$('script').addEventListener('input',autosave);
$('voiceTry').onclick=async()=>{$('voiceMsg').textContent='جارٍ توليد العينة… (قد تستغرق نصف دقيقة أول مرة)';$('voiceTry').disabled=true;try{const j=await post('/api/voice_sample',{voice:+$('voice').value});const a=$('voiceAudio');a.style.display='block';a.src=j.url+'?t='+T+'&r='+Date.now();a.play().catch(()=>{});$('voiceMsg').textContent=''}catch(e){$('voiceMsg').textContent='⚠ '+e.message}$('voiceTry').disabled=false};
function renderJob(j){const box=$('jobBox');const active=j.running||j.rc!==null;box.style.display=active?'block':'none';$('runBtn').disabled=j.running;if(!active)return;$('stage').textContent=j.stage+(j.name?' — '+j.name:'');$('pfill').style.width=(j.progress*100)+'%';
 $('eta').textContent=j.running?(j.eta?('متبقٍ ~'+j.eta+'ث'):('مضى '+j.elapsed+'ث')):'';$('log').textContent=j.log.join('\n');$('log').scrollTop=1e9;
 $('checks').innerHTML=j.checks.map(c=>'<div class="'+(c.startsWith('[PASS]')?'pass':'fail')+'">'+esc(c)+'</div>').join('');
 const done=!j.running&&j.rc===0&&j.has_video&&j.name===S.name;$('resCard').style.display=done?'block':'none';
 if(done&&!$('vid').dataset.k||done&&$('vid').dataset.k!==String(j.elapsed)+j.name){const u='/out/'+encodeURIComponent(j.name)+'/video.mp4?t='+T;if($('vid').dataset.src!==u+j.checks.length){$('vid').src=u+'&r='+Date.now();$('vid').dataset.src=u+j.checks.length;$('dl').href=u;$('dl').setAttribute('download',j.name+'.mp4')}$('vid').dataset.k=String(j.elapsed)+j.name}}
async function poll(){try{const j=await api('/api/job');renderJob(j);clearTimeout(pollT);pollT=setTimeout(poll,j.running?1500:5000)}catch(e){clearTimeout(pollT);pollT=setTimeout(poll,5000)}}
$('runBtn').onclick=async()=>{await save(true);const final=document.querySelector('input[name=q]:checked').value==='final';try{await post('/api/run',{name:S.name,final});$('resCard').style.display='none';poll()}catch(e){toast(e.message,4000)}};
$('stopBtn').onclick=async()=>{await post('/api/stop');poll()};$('logBtn').onclick=()=>{const l=$('log');l.style.display=l.style.display==='none'?'block':'none'};
$('exportBtn').onclick=async()=>{try{const j=await post('/api/export',{name:S.name});$('exmsg').textContent='تم النسخ إلى: '+j.path}catch(e){$('exmsg').textContent='⚠ '+e.message}};

const enc=encodeURIComponent;let cloudT=null,cloudStart=0,cloudRun=null;
$('autoAll').onclick=()=>{$('kind').value='auto';$('theme').value='auto';$('music').value='auto';$('sfx').checked=true;autosave();toast('تم: كل شيء تلقائي')};
async function gitRefresh(){if(!S.name)return;try{const g=await api('/api/git/info?name='+enc(S.name));let t='';
 if(!g.git)t='git غير مثبت (pkg install git)';else if(!g.inside)t='مجلد المحرك ليس مستودع git';
 else{t='المستودع: '+(g.repo||g.remote||'—')+(g.visibility?(' ('+(g.visibility==='PUBLIC'?'عام':'خاص')+')'):'')+' · الفرع: '+g.branch+' · ملفات غير مرفوعة: '+g.changed;
  const w=$('gitWarn');if(g.visibility==='PUBLIC'){w.style.display='block';w.textContent='⚠ المستودع عام: أي شخص يستطيع رؤية النص والصور والصوت التي ترفعها. اجعله خاصًا إن كان المحتوى غير جاهز للنشر.'}else w.style.display='none';
  $('privBtn').style.display=g.visibility==='PUBLIC'?'block':'none'}
 $('gitInfo').textContent=t;$('pushBtn').disabled=!(g.git&&g.inside);$('cloudBtn').disabled=!(g.git&&g.inside&&g.gh);if(g.inside&&!g.gh)$('cloudInfo').textContent='أداة gh غير مثبتة: الرفع يعمل، أما التشغيل السحابي فيحتاج pkg install gh وتسجيل الدخول.'}catch(e){$('gitInfo').textContent='⚠ '+e.message}}
async function doPush(){await save(true);const j=await post('/api/git/push',{name:S.name,message:'projects/'+S.name+': update'});toast(j.message,3500);gitRefresh()}
$('pushBtn').onclick=async()=>{$('pushBtn').disabled=true;try{await doPush()}catch(e){toast('⚠ '+e.message,6000)}$('pushBtn').disabled=false;gitRefresh()};
$('privBtn').onclick=async()=>{if(!confirm('جعل المستودع خاصًا؟ (يمكنك إعادته عامًا من GitHub)'))return;try{await post('/api/git/private');toast('أصبح المستودع خاصًا');gitRefresh()}catch(e){toast('⚠ '+e.message,5000)}};
function cloudText(r){if(!r||!r.databaseId)return 'لا توجد تشغيلات بعد';const st={queued:'في الانتظار',in_progress:'قيد التنفيذ',completed:'اكتمل'}[r.status]||r.status;const c=r.conclusion?({success:'بنجاح ✓',failure:'فشل ✗',cancelled:'أُلغي'}[r.conclusion]||r.conclusion):'';return 'التشغيل #'+r.databaseId+': '+st+' '+c}
async function cloudPoll(){try{const j=await api('/api/cloud/status');const r=j.run;cloudRun=r;const fresh=!cloudStart||(r&&r.createdAt&&(new Date(r.createdAt).getTime()>=cloudStart-90000));clearTimeout(cloudT);
 if(!fresh){$('cloudInfo').textContent='بانتظار بدء التشغيل على GitHub…';$('cloudDl').style.display='none';cloudT=setTimeout(cloudPoll,6000);return}
 $('cloudInfo').innerHTML=esc(cloudText(r))+(r&&r.url?' · <a style="color:var(--ac)" target="_blank" rel="noopener" href="'+esc(r.url)+'">فتح في GitHub</a>':'');
 const done=r&&r.status==='completed'&&r.conclusion==='success';$('cloudDl').style.display=done?'block':'none';
 if(r&&r.status&&r.status!=='completed')cloudT=setTimeout(cloudPoll,10000)}catch(e){$('cloudInfo').textContent='⚠ '+e.message}}
$('cloudRefresh').onclick=cloudPoll;
$('cloudBtn').onclick=async()=>{if(!confirm('سيُرفع المشروع إلى GitHub ثم يبدأ التوليد هناك (قد يستغرق عدة دقائق). متابعة؟'))return;$('cloudBtn').disabled=true;
 try{await doPush();cloudStart=Date.now();const q=document.querySelector('input[name=q]:checked').value==='final'?'final':'preview';await post('/api/cloud/run',{name:S.name,quality:q});toast('بدأ التوليد على GitHub');setTimeout(cloudPoll,4000)}catch(e){toast('⚠ '+e.message,7000)}$('cloudBtn').disabled=false};
$('cloudDl').onclick=async()=>{$('cloudDl').disabled=true;$('cloudInfo').textContent='جارٍ جلب الفيديو…';try{const j=await post('/api/cloud/download',{name:S.name,run_id:cloudRun.databaseId});const v=$('cvid');v.style.display='block';v.src=j.url+'?t='+T+'&r='+Date.now();$('cloudInfo').textContent='تم الجلب ✓'}catch(e){$('cloudInfo').textContent='⚠ '+e.message}$('cloudDl').disabled=false};
async function loadProject(n){S.name=n;const j=await api('/api/project?name='+encodeURIComponent(n));S.settings=j.settings;S.files=j.files;$('script').value=j.script;applyUI();localStorage.setItem('me_last',n);gitRefresh()}
async function refreshProjects(sel){const names=await api('/api/projects');fillSelect('projSel',names.map(n=>[n,n]),sel||S.name);}
$('projSel').onchange=async()=>{await save(true);await loadProject($('projSel').value)};
$('newBtn').onclick=async()=>{const n=prompt('اسم المشروع (حروف وأرقام بلا مسافات)');if(!n)return;const k=prompt('النوع: auto (تلقائي) / explainer (شرح) / ad (إعلان) / tutorial (درس)','auto')||'auto';try{const j=await post('/api/project',{name:n,settings:{kind:k}});await refreshProjects(j.name);await loadProject(j.name);show('script')}catch(e){toast(e.message)}};
(async function init(){try{S.info=await api('/api/info');fillSelect('theme',S.info.themes.map(t=>[t,THEME_AR[t]||t]),'auto');fillSelect('voice',Array.from({length:10},(_,i)=>[i,'صوت '+i]),0);
 if(!S.info.tts)$('voiceMsg').textContent='تنبيه: مكتبة sherpa-onnx غير مثبتة (pip install sherpa-onnx). يمكنك استخدام ملف صوتي مرفوع.';
 let names=await api('/api/projects');if(!names.length){const j=await post('/api/project',{name:'فيديو1',settings:{kind:'explainer'}});names=[j.name]}
 const last=localStorage.getItem('me_last');const n=names.includes(last)?last:names[0];await refreshProjects(n);await loadProject(n);poll()}catch(e){toast('تعذّر الاتصال: '+e.message,6000)}})();
</script></body></html>'''
