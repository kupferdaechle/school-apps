"""Erzeugt die öffentliche Spielseite (dist/index.html)."""
import json, base64
from data import ROLES, ARGUS, UPD, INTRO, RULES

# Selbst gehostete Schriften (statt Google Fonts): offline nutzbar, keine Daten an Dritte.
FONTS = [  # (Familie, Gewicht, Datei in assets/fonts/)
    ("Barlow", 400, "barlow-400.woff2"),
    ("Barlow", 500, "barlow-500.woff2"),
    ("Barlow", 600, "barlow-600.woff2"),
    ("Barlow Condensed", 600, "barlow-condensed-600.woff2"),
    ("Barlow Condensed", 700, "barlow-condensed-700.woff2"),
    ("IBM Plex Mono", 400, "ibm-plex-mono-400.woff2"),
    ("IBM Plex Mono", 500, "ibm-plex-mono-500.woff2"),
]
FONT_FACES = "\n".join(
    f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{f}) format("woff2")}}'
    for fam, w, f in FONTS)
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='6' fill='%2307131f'/%3E"
           "%3Cpath d='M3 15C9 7 15 18 21 11S29 8 30 12L30 18C25 13 20 21 15 17S7 15 3 21Z' fill='%235fe0b0'/%3E"
           "%3Cpath d='M0 24L10 21L18 23L26 20L32 22L32 32L0 32Z' fill='%23e8f1f7'/%3E%3C/svg%3E")


def codes_and_roles():
    """Alle gültigen Codes (Rolle, aurora-, argus-) und die Rollendaten für die Seite."""
    roles = {}
    codes = {}
    for r in ROLES:
        rid = str(r['n'])
        roles[rid] = dict(name=r['name'], job=r['job'], st=r['station'], pub=r['public'], vahl=r['vahl'],
                          abend=r['abend'], weiss=r['weiss'], geh=r['geheimnis'], ziel=r['ziel'])
        word = r['code']
        codes[word] = ['r', rid]
        u = UPD[r['n']]
        roles[rid]['u'] = u['u']; roles[rid]['uz'] = u['ziel']
        codes['aurora-' + word] = ['u', rid]
        if r['n'] <= 10:
            roles[rid]['v'] = u.get('v', u['u'])
            codes['argus-' + word] = ['v', rid]
    return roles, codes


def build(base_url):
    roles, codes = codes_and_roles()
    payload = json.dumps(dict(roles=roles, codes=codes, argus=ARGUS), ensure_ascii=False)
    enc = base64.b64encode(payload.encode('utf-8')).decode()[::-1]

    rules_html = ''.join(f'<li>{x}</li>' for x in RULES)

    html = f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Station Nordlicht</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#07131f">
<link rel="canonical" href="{base_url}">
<link rel="icon" href="{FAVICON}">
<style>
{FONT_FACES}
</style>
<style>
:root{{color-scheme:dark;--bg:#07131f;--bg2:#0e2235;--ink:#e8f1f7;--mute:#9fb6c8;--ice:#bfe3f2;--aur:#5fe0b0;--sig:#ff7a3d;--line:#21405a}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Barlow,system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3{{font-family:"Barlow Condensed",Barlow,sans-serif;line-height:1.05;margin:0}}
main{{max-width:760px;margin:0 auto;padding:0 18px 60px}}
button,input{{font:inherit}}
:focus-visible{{outline:3px solid var(--aur);outline-offset:2px}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style></head><body>

<style>
.hero{{position:relative;min-height:42vh;display:flex;align-items:flex-end;overflow:hidden}}
.hero svg{{position:absolute;inset:0;width:100%;height:100%}}
.hero .t{{position:relative;z-index:1;max-width:760px;margin:0 auto;width:100%;padding:0 18px 22px}}
/* Lesbarkeit: dunkler Verlauf hinter Titel und Untertitel (sonst weiß auf Schnee) */
.hero::after{{content:"";position:absolute;left:0;right:0;bottom:0;height:min(190px,60%);background:linear-gradient(rgba(7,19,31,0),rgba(7,19,31,.82) 55%,var(--bg));pointer-events:none}}
.hero h1{{font-size:clamp(40px,9vw,64px);letter-spacing:.01em}}
.hero p{{margin:.3em 0 0;color:var(--ice);font-size:18px}}
.aur{{animation:wave 9s ease-in-out infinite alternate;transform-origin:center}}
@keyframes wave{{to{{transform:translateY(14px) scaleX(1.06);opacity:.75}}}}
</style>
<header class="hero">
<svg viewBox="0 0 800 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03080f"/><stop offset="1" stop-color="#0e2235"/></linearGradient>
<linearGradient id="a1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fe0b0" stop-opacity="0"/><stop offset=".55" stop-color="#5fe0b0" stop-opacity=".55"/><stop offset="1" stop-color="#3aa6c9" stop-opacity="0"/></linearGradient></defs>
<rect width="800" height="420" fill="url(#sky)"/>
<g fill="#fff" opacity=".7"><circle cx="60" cy="40" r="1.2"/><circle cx="190" cy="80" r="1"/><circle cx="320" cy="30" r="1.4"/><circle cx="470" cy="60" r="1"/><circle cx="600" cy="25" r="1.3"/><circle cx="720" cy="70" r="1"/><circle cx="760" cy="140" r="1.1"/><circle cx="110" cy="150" r="1"/></g>
<path class="aur" d="M-20 170 C120 60 260 210 400 110 S640 40 820 150 L820 250 C640 150 520 260 400 200 S140 170 -20 270Z" fill="url(#a1)"/>
<path d="M0 330 L140 300 L260 318 L420 292 L560 312 L700 296 L800 308 L800 420 L0 420Z" fill="#c9dce8"/>
<path d="M0 352 L800 340 L800 420 L0 420Z" fill="#e8f1f7"/>
<g transform="translate(250 250)">
<rect x="0" y="40" width="300" height="52" rx="4" fill="#1b3a52"/>
<rect x="40" y="18" width="110" height="30" rx="3" fill="#24506f"/>
<g fill="#ffd27a"><rect x="14" y="56" width="22" height="12"/><rect x="60" y="56" width="22" height="12"/><rect x="200" y="56" width="22" height="12"/><rect x="250" y="56" width="22" height="12"/><rect x="60" y="26" width="18" height="10"/></g>
<rect x="104" y="56" width="22" height="12" fill="#ff7a3d"/>
<line x1="230" y1="40" x2="230" y2="-30" stroke="#9fb6c8" stroke-width="3"/><circle cx="230" cy="-34" r="4" fill="#ff7a3d"/>
<rect x="-6" y="88" width="312" height="10" fill="#e8f1f7"/>
</g>
</svg>
<div class="t"><h1>Station Nordlicht</h1><p>Tod im Eis · Antarktis, 15. Juni, 07:30 Uhr</p></div>
</header>

<style>
.code{{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:18px;margin:-6px 0 22px;position:relative}}
.code label{{display:block;font-weight:600;margin-bottom:8px}}
.code form{{display:flex;gap:8px;flex-wrap:wrap}}
.code input{{flex:1 1 200px;font-size:18px;padding:12px 14px;border-radius:8px;border:1px solid var(--line);background:#04101b;color:var(--ink)}}
.code button{{padding:12px 20px;border-radius:8px;border:0;background:var(--aur);color:#04211a;font-weight:600;min-height:48px;cursor:pointer}}
.err{{color:var(--sig);margin:8px 0 0;min-height:1.2em}}
.brief{{border-left:4px solid var(--aur);padding:2px 0 2px 16px;margin:0 0 18px}}
.brief h2{{font-size:26px;margin-bottom:6px}}
details{{background:var(--bg2);border-radius:10px;padding:12px 16px;margin-bottom:22px}}
summary{{cursor:pointer;font-weight:600}}
details ul{{margin:10px 0 0;padding-left:20px}}
</style>
<main>
<section class="code">
<label for="c">Dein Code (steht auf deiner Karte)</label>
<form id="f"><input id="c" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="z. B. wort-wort"><button>Öffnen</button></form>
<p class="err" id="e" role="status"></p>
</section>

<section class="brief"><h2>Lagebericht der Leitstelle</h2><p>{INTRO}</p></section>
<details><summary>Spielregeln</summary><ul>{rules_html}</ul></details>

<style>
.role{{scroll-margin-top:12px}}
.tag{{display:inline-block;background:var(--aur);color:#04211a;font-weight:600;border-radius:999px;padding:2px 12px;font-size:14px}}
.tag.kf{{background:var(--ice)}}
.role h2{{font-size:clamp(36px,8vw,52px);margin:10px 0 2px}}
.role .job{{color:var(--ice);font-size:20px;margin:0 0 18px}}
.blk{{border-top:1px solid var(--line);padding:16px 0}}
.blk h3{{font-size:22px;color:var(--ice);margin-bottom:6px}}
.blk p{{margin:0;white-space:pre-line}}
.tl{{list-style:none;margin:0;padding:0}}
.tl li{{display:grid;grid-template-columns:7.2em minmax(0,1fr);gap:10px;padding:6px 0;border-bottom:1px dashed var(--line)}}
.tl b{{font-family:"IBM Plex Mono",monospace;font-weight:500;color:var(--aur);font-size:15px}}
.secret{{background:#2a1408;border:2px solid var(--sig);border-radius:12px;padding:16px;margin:8px 0}}
.secret h3{{color:var(--sig)}}
.goal{{background:#0b2a22;border:2px solid var(--aur);border-radius:12px;padding:16px;margin:8px 0}}
.goal h3{{color:var(--aur)}}
.srv{{margin-top:30px;background:#020a12;border:2px solid var(--sig);border-radius:12px;padding:18px}}
.srv h2{{font-size:32px;color:var(--sig);margin-bottom:10px}}
.log{{font-family:"IBM Plex Mono",monospace;font-size:14px;list-style:none;padding:0;margin:0 0 14px}}
.log li{{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:10px;padding:5px 0;border-bottom:1px solid #12283b}}
.log b{{color:var(--sig);font-weight:500}}
.end{{margin-top:22px;padding:16px;border-radius:12px;background:var(--bg2);font-weight:600}}
.hint{{color:var(--mute);font-size:15px;margin-top:20px}}
</style>
<section id="out" aria-live="polite"></section>
<p class="hint">Tipp: Lies dir alles in Ruhe durch und präge dir deine Zeiten ein. Den Bildschirm zeigst du niemandem.</p>
</main>

<script>
{{
const D=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob("{enc}".split("").reverse().join("")),c=>c.charCodeAt(0))));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
const out=document.getElementById('out'),err=document.getElementById('e'),inp=document.getElementById('c');
const st={{r:null,u:null,k:null}};
function save(){{try{{sessionStorage.setItem('nordlicht',JSON.stringify(st))}}catch(x){{}}}}
function render(){{
 if(!st.r){{out.innerHTML='';return}}
 const R=D.roles[st.r];
 let h=`<article class="role" id="rolle"><span class="tag ${{R.st==='Kap Frost'?'kf':''}}">${{R.st==='Kap Frost'?'Außencamp Kap Frost':'Station Nordlicht'}}</span>
 <h2>${{esc(R.name)}}</h2><p class="job">${{esc(R.job)}}</p>
 <div class="blk"><h3>Das wissen alle über dich</h3><p>${{esc(R.pub)}}</p></div>
 <div class="blk"><h3>Du und Vahl</h3><p>${{esc(R.vahl)}}</p></div>
 <div class="blk"><h3>Dein gestriger Abend</h3><ul class="tl">${{R.abend.map(a=>`<li><b>${{esc(a[0])}}</b><span>${{esc(a[1])}}</span></li>`).join('')}}</ul></div>
 <div class="blk"><h3>Was du gesehen und gehört hast</h3><p>${{esc(R.weiss)}}</p></div>
 <div class="secret"><h3>Dein Geheimnis</h3><p>${{esc(R.geh)}}</p></div>
 <div class="goal"><h3>Dein Ziel</h3><p>${{esc(R.ziel)}}</p></div></article>`;
 if(st.u){{
  const txt=st.k==='v'?R.v:R.u;
  h+=`<section class="srv" id="server"><h2>ARGUS ist wieder online</h2>
  <ul class="log">${{D.argus.map(a=>`<li><b>${{esc(a[0])}}</b><span>${{esc(a[1])}}</span></li>`).join('')}}</ul>
  <div class="blk"><h3>Neu nur für dich</h3><p>${{esc(txt)}}</p></div>
  <div class="goal"><h3>Dein neues Ziel</h3><p>${{esc(R.uz)}}</p></div></section>
  <p class="end">Zum Schluss: Wer trägt Schuld an Vahls Tod, und wie viel? Schreib deine Antwort mit Begründung auf.</p>`;
 }}
 out.innerHTML=h;
}}
function use(raw,scroll){{
 const c=String(raw||'').trim().toLowerCase().replace(/^#/,'').replace(/\\s+/g,'-');
 if(!c)return;
 const m=D.codes[c];
 if(!m){{err.textContent='Diesen Code gibt es nicht. Prüfe die Schreibweise auf deiner Karte.';return}}
 err.textContent='';
 if(m[0]==='r'){{if(st.r!==m[1]){{st.u=null;st.k=null}}st.r=m[1]}}
 else{{st.r=m[1];st.u=true;st.k=m[0]}}
 save();render();inp.value='';
 if(scroll){{const t=document.getElementById(m[0]==='r'?'rolle':'server');t&&t.scrollIntoView({{behavior:'smooth'}})}}
}}
document.getElementById('f').addEventListener('submit',e=>{{e.preventDefault();use(inp.value,true)}});
try{{const s=JSON.parse(sessionStorage.getItem('nordlicht')||'null');if(s&&s.r&&D.roles[s.r]){{Object.assign(st,s)}}}}catch(x){{}}
render();
if(location.hash.length>1)use(decodeURIComponent(location.hash.slice(1)),true);
addEventListener('hashchange',()=>use(decodeURIComponent(location.hash.slice(1)),true));
}}
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{{}}));
</script>
</body></html>'''
    return html
