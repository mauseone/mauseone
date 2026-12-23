"""Builds the static pages of mauseone.com from one shared header/footer.
Run: python3 build.py   (pages are written next to this file)"""
import json, re, html, sys, os
MODE = sys.argv[1] if len(sys.argv) > 1 else "preview"   # preview = relative links (Claude artifact), live = mauseone.com
OUT = "." if MODE == "preview" else sys.argv[2] if len(sys.argv) > 2 else "dist"
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos.json")))
PHOTOS, EXTRAS = D["PHOTOS"], D["EXTRAS"]
BYID = {p["id"]: p for p in PHOTOS + EXTRAS}
SITE = "https://mauseone.com"
BUTTONDOWN = "mauseone"
E = html.escape

def print_html(p, eager=False, style=""):
    yr = p["date"].split()[-1]
    title = f'<div class="title">“{E(p["title"])}”</div>' if p.get("title") else ""
    note = E(p["back"]) if p.get("back") else '<span style="opacity:.45">(one-liner to come)</span>'
    specs = "".join(f"<span>{E(s)}</span>" for s in p["specs"])
    st = f' style="{style}"' if style else ""
    return (f'<figure class="print{" tall" if p["h"]>p["w"] else ""}"{st} tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="{E(p["place"])}, {yr}. Press to turn the print over." data-id="{p["id"]}">'
            f'<div class="card"><div class="face front"><img src="img/{p["id"]}.jpg" width="{p["w"]}" height="{p["h"]}" alt="{E(p["alt"])}" loading="{"eager" if eager else "lazy"}" decoding="async"></div>'
            f'<div class="face back" aria-hidden="true"><div><div class="row"><div class="place">{E(p["place"])}</div><div class="date">{E(p["date"])}</div></div>{title}</div>'
            f'<div class="note">{note}</div><div><div class="specs">{specs}</div><div class="stamp">Proof of life · Mause</div></div></div></div>'
            f'<figcaption class="cap"><span>{E(p["place"])}, {yr}</span><span class="turn">↻ <span class="a">turn over</span><span class="b">turn back</span></span></figcaption></figure>')

def rows2(items):
    out = []
    for i in range(0, len(items), 2):
        r = items[i:i+2]
        cells = "".join(print_html(p, style=f"flex:{p['w']/p['h']:.4f} 1 0") for p in r)
        if len(r) == 1:
            cells += f'<div class="ghost" style="flex:{r[0]["w"]/r[0]["h"]:.4f} 1 0"></div>'
        out.append(f'<div class="r2">{cells}</div>')
    return "".join(out)

# photos.js is generated from photos.json so the browser and the build share one list
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "photos.js"), "w") as f:
    f.write("// Generated from photos.json by build.py. Edit photos.json, not this file.\n")
    for k in ["PHOTOS","EXTRAS","HERO_POOL","FRONT_POOL","SERIES"]:
        f.write(f"window.{k} = {json.dumps(D[k], ensure_ascii=False)};\n")

FOOTER_LINE = "Shot by Mause, between meetings."

def head(title, desc, og="hero-8554.jpg"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="The mauseone.com website mockup: street photography by Mause from Singapore. A dark espresso-and-bone site where every photo is a print you can click to turn over and read the back: place, date, a one-line note and camera settings. Pages for the 25-frame set, series, notes and a coffee invitation.">
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="img/{og}">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/instrument-serif-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css">
</head>
<body>
"""

def nav(current, solid=True):
    items = [("work.html","Work"),("notes.html","Notes"),("about.html","About")]
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h==current else ""}>{t}</a>' for h,t in items)
    return f'<header class="top{" solid" if solid else ""}"><a class="logo" href="index.html" aria-label="Mause, home">m<span>.</span></a><nav aria-label="Main">{links}</nav></header>\n'

def foot():
    return f"""<footer class="foot"><div class="wrap">
  <span>© Mause · Singapore · {FOOTER_LINE}</span>
  <span><a href="https://instagram.com/mause.one">@mause.one</a> · <a href="about.html#coffee">Say hi</a></span>
</div></footer>
<script src="photos.js"></script>
<script src="site.js"></script>
"""

SIGNUP = """<section class="signup" aria-labelledby="su">
  <div><h2 id="su">New stuff, when I have it.</h2><p class="lede" style="margin:12px 0 0">New photos, the odd note. Could be a month. I have a day job. One short email, nothing else.</p></div>
  <form action="https://buttondown.com/api/emails/embed-subscribe/mauseone" method="post" target="_blank"><label for="em" style="position:absolute;left:-9999px">Email address</label><input id="em" name="email" type="email" placeholder="you@example.com" autocomplete="email" required><input type="hidden" name="embed" value="1"><button class="btn" type="submit">Notify me</button></form>
  <p class="msg" aria-live="polite" aria-atomic="true"></p>
</section>"""

pages = {}

# ---------- HOME ----------
pages["index.html"] = head("Mause — Proof of life. Street photography from Singapore.",
  "Street photography by Mause, based in Singapore. Seoul, Tokyo, Hong Kong and Yogyakarta.", "hero-8554.jpg") + nav("", solid=False) + """
<style>
.hero{position:relative;min-height:100vh;min-height:100svh;display:flex;align-items:flex-end;overflow:hidden;background:#000}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(26,23,20,.7),rgba(26,23,20,0) 18%),linear-gradient(90deg,rgba(26,23,20,.85),rgba(26,23,20,.35) 40%,rgba(26,23,20,0) 65%),linear-gradient(0deg,rgba(26,23,20,.95),rgba(26,23,20,0) 45%)}
.hero .copy{position:relative;z-index:1;padding:0 clamp(20px,5vw,56px) 10vh}
.hero h1{font-size:clamp(60px,10vw,140px);line-height:.95}
.hero .by{font:italic 400 clamp(22px,2.4vw,30px) var(--serif);margin:12px 0 0}
.hero .sub{font-size:15px;color:var(--bone);opacity:.85;margin:8px 0 0}
.hero .cta{margin-top:26px}
.btn.solid{background:var(--bone);color:var(--bg)}
.btn.solid:hover{background:transparent;color:var(--bone)}
.hero .place{position:absolute;right:clamp(20px,5vw,56px);bottom:4vh;z-index:1;font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
@media(max-width:700px){.hero::after{background:linear-gradient(0deg,rgba(26,23,20,.95),rgba(26,23,20,.6) 45%,rgba(26,23,20,0) 75%)}.hero .place{left:clamp(20px,5vw,56px);right:auto}}
.few{padding-top:80px}
.few .head{display:flex;justify-content:space-between;align-items:baseline;gap:16px;margin-bottom:28px}
.few .head h2{font-size:clamp(28px,3.4vw,40px)}
.row3{display:flex;gap:clamp(16px,2.4vw,32px);align-items:flex-start}
@media(max-width:760px){.row3{flex-direction:column}.row3 .print{flex:none!important;width:100%}}
.doors{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:80px 0 0}
.doors a{display:block;text-decoration:none;border-top:1px solid var(--line);padding:18px 0}
.doors b{display:block;font:400 28px/1.1 var(--serif)}
.doors span{color:var(--muted);font-size:13px}
.doors a:hover b{color:var(--ox2)}
@media(max-width:760px){.doors{grid-template-columns:repeat(2,minmax(0,1fr))}}
.coffee{margin-top:72px;font:400 clamp(26px,3.4vw,40px)/1.2 var(--serif);max-width:24ch}
.coffee a{color:var(--bone)}
</style>
<main>
<section class="hero" id="hero"><img id="heroimg" src="img/hero-8554.jpg" style="object-position:50% 28%" alt='""" + E(BYID["8554"]["alt"]) + """' fetchpriority="high">
  <div class="copy"><h1>Proof of life.</h1><p class="by">Street photography by Mause.</p><p class="sub">Every frame has a story on the back.</p><a class="btn solid cta" href="work.html">Start here →</a></div>
  <p class="place" id="heroplace">Hong Kong</p>
</section>

<div class="wrap">
<section class="few" aria-labelledby="few">
  <div class="head"><h2 id="few">A few frames</h2><a class="link" href="work.html">See more →</a></div>
  <div class="row3" id="front">""" + "".join(print_html(BYID[i], eager=True, style=f"flex:{BYID[i]['w']/BYID[i]['h']:.4f} 1 0") for i in ["6467","2170","2799"]) + """</div>
</section>

<nav class="doors" aria-label="Series">
  <a href="series-rest.html"><b>Rest</b><span>People, finally sitting down</span></a>
  <a href="series-screens.html"><b>Screens</b><span>Lit from below</span></a>
  <a href="series-light.html"><b>Light</b><span>It got there first</span></a>
  <a href="series-left-behind.html"><b>Left Behind</b><span>After everyone’s gone</span></a>
</nav>

<p class="coffee">Say hi. <a class="link" href="about.html#coffee">I reply to everyone.</a></p>
""" + SIGNUP + """
</div>
</main>
""" + foot() + """<script>
{
  const p = pickHero();
  const img = document.getElementById('heroimg');
  img.src = (window.ASSET||'') + 'img/hero-' + p.id + '.jpg' + (window.V ? '?v=' + window.V : ''); img.alt = p.alt;
  const pos = {'5120':'72% 40%','8554':'50% 28%','5946':'55% 50%','1904':'60% 50%','4183':'50% 45%','3477':'50% 55%'};
  img.style.objectPosition = pos[p.id] || '50% 50%';
  document.getElementById('heroplace').textContent = p.place;
  const fr=document.getElementById('front'); renderPrints(fr, pickFront(p.id), {eager:true});
  fr.querySelectorAll('.print').forEach(el=>{const p=PHOTOS.find(x=>x.id===el.dataset.id); el.style.flex=(p.w/p.h)+' 1 0'});
}
</script>
</body></html>
"""

# ---------- WORK ----------
pages["work.html"] = head("25 Frames, 2026 — Mause", "Twenty-five street photographs from Seoul, Tokyo, Hong Kong and Yogyakarta by Mause.") + nav("work.html") + """
<style>
.intro{padding:72px 0 24px}
.intro h1{font-size:clamp(48px,7vw,96px)}
.intro .lede{font-size:18px;margin-top:18px}
.seq{display:grid;gap:clamp(72px,10vw,140px);padding:56px 0}
.seq .print{width:100%;max-width:1000px;justify-self:center}
.seq .print.tall{max-width:640px}
.seq .n{font:italic 400 15px var(--serif);color:var(--muted);margin-bottom:10px}
.end{font:400 clamp(26px,3.4vw,40px)/1.2 var(--serif);max-width:26ch;padding:40px 0 0}
</style>
<main class="wrap">
<section class="intro">
  <h1>25 Frames, 2026</h1>
  <p class="lede">Twenty-five pictures from a year of walking around other people's cities. Just where and when on the front. Tap a print to turn it over.</p>
</section>
<div class="seq">""" + "".join(f'<div style="display:grid">{print_html(p, eager=i<2)}</div>' for i,p in enumerate(PHOTOS)) + """</div>
<p class="end">That's the year. See you in December 2027. Hopefully with better pictures.</p>
""" + SIGNUP + """
</main>
""" + foot() + "</body></html>\n"

# ---------- SERIES ----------
SERIES_LIST = [("rest","Rest"),("screens","Screens"),("light","Light"),("left-behind","Left Behind")]
for key, name in SERIES_LIST:
    pages[f"series-{key}.html"] = head(f"{name} — a series by Mause", f"{name}: a street photography series by Mause.") + nav("") + f"""
<style>
.intro{{padding:72px 0 24px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:40px;align-items:end}}
.intro h1{{font-size:clamp(56px,8vw,112px)}}
.intro p{{font:400 clamp(20px,2.2vw,26px)/1.35 var(--serif);margin:0;color:var(--bone)}}
@media(max-width:760px){{.intro{{grid-template-columns:1fr}}}}
.grid2{{display:grid;gap:clamp(32px,5vw,64px);padding:48px 0}}
.r2{{display:flex;gap:clamp(20px,3vw,40px);align-items:flex-start}}
@media(max-width:760px){{.r2{{flex-direction:column}}.r2>*{{flex:none!important;width:100%}}.r2 .ghost{{display:none}}}}
.backlink{{display:inline-block;margin-top:40px}}
.empty{{border:1px dashed var(--line);padding:56px 24px;text-align:center;color:var(--muted);margin:48px 0}}
.other{{display:flex;flex-wrap:wrap;gap:12px 28px;border-top:1px solid var(--line);padding-top:24px;margin-top:40px}}
</style>
<main class="wrap">
<a class="link backlink" href="index.html" onclick="if(document.referrer&&history.length>1){{history.back();return false}}">← Back</a>
<section class="intro" style="padding-top:32px"><h1>{name}</h1><p>{E(D["SERIES"][key]["blurb"])}</p></section>
{('<div class="grid2">' + rows2([p for p in PHOTOS+EXTRAS if key in p["series"]]) + '</div>') if any(key in p["series"] for p in PHOTOS+EXTRAS) else '<div class="empty">Nothing here yet. These frames are still on the hard drive, waiting for an edit.</div>'}
<nav class="other" aria-label="Other series">{''.join(f'<a class="link" href="series-{k}.html">{n}</a>' for k,n in SERIES_LIST if k!=key)}<a class="link" href="work.html">All 25</a></nav>
</main>
""" + foot() + "</body></html>\n"

# ---------- NOTES ----------
pages["notes.html"] = head("Notes — Mause", "Field notes, essays and experiments in street photography by Mause.") + nav("notes.html") + """
<style>
.intro{padding:72px 0 32px}
.intro h1{font-size:clamp(56px,8vw,112px)}
.list{border-top:1px solid var(--line)}
.item{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:32px;padding:32px 0;border-bottom:1px solid var(--line);text-decoration:none;align-items:center}
.item img{aspect-ratio:3/2;object-fit:cover;width:100%}
.item h2{font-size:clamp(28px,3.4vw,44px)}
.item p{color:var(--muted);margin:10px 0 0;max-width:56ch}
.item .k{font-size:12px;color:var(--ox2);letter-spacing:.04em;margin-bottom:8px}
.item:hover h2{color:var(--ox2)}
@media(max-width:760px){.item{grid-template-columns:1fr}}
.soon{color:var(--muted);padding:32px 0;font:italic 400 22px var(--serif)}
</style>
<main class="wrap">
<section class="intro"><h1>Notes</h1><p class="lede" style="margin-top:16px">How I learn, written down. Not gear reviews, mostly.</p></section>
<div class="list">
  <a class="item" href="note-27mm.html">
    <img src="img/notes/27mm/2395.jpg" alt="A frame from Seoul, December 2026, shot on the Voigtländer 27mm" loading="lazy">
    <div><div class="k">Field notes · Seoul · Dec 2026</div><h2>27mm: a distance I couldn't quite close (yet)</h2><p>A manual lens, 955 frames I didn't like, and a flat battery that taught me more than the lens did.</p></div>
  </a>
</div>
<p class="soon">More notes coming. I'm busy getting rejected by strangers for material.</p>
</main>
""" + foot() + "</body></html>\n"


SECTIONS = {
 "01-missed-focus": ("Missed focus", ["0082","6172","6397","6588"]),
 "02-seoul-day-2": ("Seoul, Day 2", ["1324","1603","1629","1918","2159","2193"]),
 "03-return-to-35mm": ("The return to 35mm", ["1745","1752","1811","1814","1887","1942"]),
 "04-return-to-27mm": ("The return to 27mm", ["2395","2647","2792","2869","3212","3309"]),
}
def gal(key):
    name, ids = SECTIONS[key]
    figs = "".join(f'<img src="img/notes/27mm/{i}.jpg" width="1400" height="933" loading="lazy" alt="{name}: frame {n+1}{', Seoul, December 2026' if key!='01-missed-focus' else ''}">' for n,i in enumerate(ids))
    return f'<h2 class="g">{name}</h2><div class="gal">{figs}</div>'

pages["note-27mm.html"] = head("27mm: a distance I couldn't quite close (yet) — Mause", "Field notes on the Voigtländer Ultron 27mm f/2: a street photography trip to Seoul, 955 frames, a flat battery and a lesson.", "notes/27mm/2395.jpg") + nav("notes.html") + """
<style>
.art{max-width:760px;margin:0 auto;padding:64px 0 24px}
.art .k{font-size:13px;color:var(--ox2);letter-spacing:.03em}
.art h1{font-size:clamp(40px,6vw,72px);margin:12px 0}
.art .sub{font:italic 400 22px var(--serif);color:var(--muted);margin:0 0 40px}
.art p{font-size:19px;line-height:1.7;margin:0 0 1.1em}
.art .beat{font:400 clamp(24px,3vw,32px)/1.25 var(--serif);margin:1.4em 0}
.g{font-size:clamp(26px,3vw,36px);margin:56px 0 18px}
.gal{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:0 calc(-1 * clamp(0px,12vw,180px)) 40px}
@media(max-width:900px){.gal{margin-inline:0}}
@media(max-width:600px){.gal{grid-template-columns:1fr}}
.back2{display:inline-block;margin-top:24px}
</style>
<main class="wrap">
<article class="art">
<a class="link" href="notes.html">← Notes</a>
<p class="k" style="margin-top:32px">Field notes · Seoul · December 2026</p>
<h1>27mm: a distance I couldn't quite close (yet)</h1>
<p class="sub">Field notes on the Voigtländer Ultron 27mm f/2</p>
<p>Apprehension. That was the feeling at the beginning of the trip. I wasn't sure if I would come home with any photographs worth keeping. I had brought along my trusty Fujinon XF 35mm f/1.4 as a backup, but I was determined not to use it.</p>
<p>I purchased the Voigtländer 27mm f/2 in September 2026, largely out of frustration with autofocus. Whether it was Fuji's autofocus or the 35mm itself, I had missed enough moments to warrant a change.</p>
""" + gal("01-missed-focus") + """
<p>I'm not saying that these photographs would have been contenders for photo of the year had the focus been right, but you get what I mean.</p>
<p>Following my Hong Kong trip in June, I spent considerable time researching alternatives. Mates recommended the Fujinon 33mm f/1.4, the 27mm f/2.8 and the Viltrox 35mm f/1.4. Countless articles and YouTube videos later, one lens kept coming up: the Voigtländer 27mm f/2.</p>
<p>It's manual, it's a pancake, and if I miss focus, it's entirely my own doing. I was sold.</p>
<p>I spent the next couple of months getting acquainted with the lens. I loved the tactile experience, although focusing quickly took some getting used to. What I wasn't quite sold on, however, was the framing.</p>
<p>Then came Seoul, arguably the most hyped-up tourist destination of 2026, at least in Singapore. Not that it mattered much to me. My photography has never been particularly tied to a location. Kill me if I start showcasing temples, shrines and mountains. I'm more interested in framing moments.</p>
<p class="beat">The first few days went largely as expected. Horribly.</p>
<p>On Day 2 alone, I shot 955 photographs without a single one that I was happy with. Here are some of them.</p>
""" + gal("02-seoul-day-2") + """
<p>Interestingly, focusing was no longer my main concern. I had seemingly solved the problem that prompted the purchase in the first place, only to find myself struggling with something else: composition.</p>
<p>Several cigarettes were smoked at the hotel rooftop bar, wondering if I was perhaps not the photographer I thought I was.</p>
<p>Day 4 came, and things weren't getting much better. Somewhere around midday, my X-T5 battery died, leaving me with my spare body and the 35mm attached.</p>
<p class="beat">So much for determination.</p>
<p>Within minutes, the photographs started coming back.</p>
<p>Along with the autofocus issues, of course.</p>
""" + gal("03-return-to-35mm") + """
<p>I was beginning to understand my problem with composition. I had been trying to accommodate the frame when, all along, my instinct had been to photograph moments. Everything else was secondary.</p>
<p>I was too focused on making the 27mm work rather than making photographs with the 27mm.</p>
<p>Back on the 27mm, the next few days felt like I'd found the very slippers Jesus wore to walk on water.</p>
<p class="beat">Man, I was back in my element.</p>
<p>Some of my favourite photographs from those days are already on this site, but here are a few others that didn't make the collection.</p>
""" + gal("04-return-to-27mm") + """
<p>It was as if there were two different versions of Mause in Seoul: one before the battery died and another after. All it took was a flat battery for me to realise what I'd been doing wrong.</p>
<p>On the plane home, I wondered if the trip had been worth it.</p>
<p>Absolutely. For the lessons learnt, if nothing else. And, of course, the now infamous 955 photographs.</p>
<p>Is the 27mm for me? Maybe. I just need to remind myself that I'm out there to make photographs with a 27mm, not to make the 27mm work.</p>
<p class="beat">Onwards to the next one, then.</p>
<a class="link back2" href="notes.html">← Notes</a>
</article>
""" + SIGNUP + """
</main>
""" + foot() + "</body></html>\n"

# ---------- COFFEE / ABOUT ----------
pages["about.html"] = head("About Mause — street photographer in Singapore", "Mause is a street photographer in Singapore. Say hi, let's talk street photography over coffee.") + nav("about.html") + """
<style>
.intro{padding:72px 0 24px}
.intro h1{font-size:clamp(56px,8vw,112px)}
.story{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);padding:48px 0;align-items:start}
.story .txt{position:sticky;top:110px}
.story .txt p{font-size:18px;max-width:52ch}
.story .txt .big{font:400 clamp(26px,3vw,36px)/1.2 var(--serif);margin:28px 0}
.story figure{margin:0 0 28px}
.story figcaption{font-size:12px;color:var(--muted);margin-top:8px}
@media(max-width:760px){.story{grid-template-columns:1fr}.story .txt{position:static}}
.invite{border-top:1px solid var(--line);padding:56px 0;display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:40px;align-items:start}
.invite h2{font-size:clamp(36px,5vw,64px)}
.invite p{font-size:18px;max-width:52ch}
.contact{display:grid;gap:16px;font-size:20px;justify-items:start;align-self:center}
.contact small{display:block;color:var(--muted);font-size:13px}
@media(max-width:760px){.invite{grid-template-columns:1fr}}
</style>
<main class="wrap">
<section class="intro"><h1>About</h1></section>

<section class="story">
  <div>
    <figure><img src="img/about-2010.jpg" alt="An early architectural photograph of Marina Bay, Singapore, 2010, with no people in it" loading="lazy"><figcaption>Singapore, 2010. Notice anything missing?</figcaption></figure>
    <figure><img src="img/about-1109.jpg" alt="Yogyakarta, 2025: a tuk-tuk driver seen between two motorcycle helmets in traffic, with a rider's face in a mirror" loading="lazy"><figcaption>Yogyakarta, 2025. The first one.</figcaption></figure>
    <figure style="max-width:78%"><img src="img/1712.jpg" alt="An andong driver in Yogyakarta rests his chin on his hand, framed by the cart canopy" loading="lazy"><figcaption>Yogyakarta, 2025. Same night, a little closer.</figcaption></figure>
  </div>
  <div class="txt">
    <p>I'm Mause. I live in Singapore and work in an office, like most people here.</p>
    <p>In 2010 I bought a camera to photograph buildings. That's one of the first pictures I took. Not a single person in it.</p>
    <p>Then I stopped for fifteen years. Life, work, the usual.</p>
    <p>In Yogyakarta, at the end of 2025, I picked the camera up again. The photo before this one was a soufflé. Then this: a tuk-tuk driver on an ordinary day. It meant nothing to him. He has no idea I took it. He might see it at eighty, or never. He might be rich one day, who knows. But for one moment of his life he was a tuk-tuk driver going about his day, thinking god knows what, and now that moment can't disappear. That was the start of the addiction. I only noticed the face in the mirror a year later.</p>
    <p class="big">Bought the camera for buildings. Kept getting distracted by the people in front of them.</p>
    <p>I shoot with a Fujifilm and a manual-focus lens that forgives nothing. I learn from Fan Ho for the light, Vivian Maier for not caring who's watching, and Matt Stuart for patience. Still working on all three.</p>
  </div>
</section>

<section class="invite" id="coffee" aria-labelledby="inv">
  <div>
    <p style="font:italic 400 22px var(--serif);color:var(--ox2);margin:0 0 8px">Coffee with Mause</p>
    <h2 id="inv">Say hi. I reply to everyone.</h2>
    <p>If you like street photography, I'd like to meet you. No workshop, no fee, no portfolio review. Just coffee and talk about pictures: what we're trying, and what isn't working. If we end up walking around with cameras afterwards, great. If not, it was still good coffee.</p>
    <p style="color:var(--muted)">Want to print or use a photo? Ask me. That's the whole process.</p>
  </div>
  <div class="contact">
    <a class="link" href="mailto:hello@mauseone.com">hello@mauseone.com</a>
    <a class="link" href="https://instagram.com/mause.one">@mause.one on Instagram</a>
    <small>I'm in Singapore. Coffee's on whoever lost the last argument.</small>
  </div>
</section>
""" + SIGNUP + """
</main>
""" + foot() + "</body></html>\n"


# ---------- THANKS (Buttondown redirect) ----------
pages["thanks.html"] = head("You're in — Mause", "Thanks for subscribing.") + nav("") + """
<main class="wrap" style="min-height:70vh;display:grid;place-content:center;text-align:center">
  <h1 style="font-size:clamp(56px,9vw,120px)">You're in.</h1>
  <p style="font:italic 400 26px var(--serif);color:var(--muted);margin:16px auto 8px;max-width:30ch">If you haven't yet, check your inbox and confirm. Then I'll write when there's something new.</p>
  <p style="color:var(--muted);margin:0 0 32px">Could be a month. I have a day job.</p>
  <p style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap"><a class="btn" href="work.html">See the 25</a><a class="btn" href="index.html">Home</a></p>
</main>
""" + foot() + "</body></html>\n"

# ---------- 404 ----------
pages["404.html"] = head("Nothing here — Mause", "Page not found.") + nav("") + """
<main class="wrap" style="min-height:70vh;display:grid;place-content:center;text-align:center">
  <h1 style="font-size:clamp(56px,9vw,120px)">You found nothing.</h1>
  <p style="font:italic 400 26px var(--serif);color:var(--muted);margin:16px 0 32px">Very street photography of you.</p>
  <p><a class="btn" href="index.html">Go back home</a></p>
</main>
""" + foot() + "</body></html>\n"

LIVE_PATHS = {"thanks.html":"thanks.html","index.html":"index.html","work.html":"work.html","notes.html":"notes.html","about.html":"about.html","404.html":"404.html","note-27mm.html":"journal/27mm/index.html"}
LIVE_URLS = {"thanks.html":"/thanks","index.html":"/","work.html":"/work","notes.html":"/notes","about.html":"/about","note-27mm.html":"/journal/27mm/"}
for k,_ in SERIES_LIST:
    LIVE_PATHS[f"series-{k}.html"] = f"series/{k}.html"; LIVE_URLS[f"series-{k}.html"] = f"/series/{k}"

GTAG = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-DSXXSWSEEG"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-DSXXSWSEEG');</script>
"""

import time
VER = time.strftime("%Y%m%d%H%M")

def to_live(name, c):
    c = re.sub(r'<meta name="claude:search"[^>]*>\n', "", c)
    # page links
    for f, u in sorted(LIVE_URLS.items(), key=lambda x: -len(x[0])):
        c = c.replace(f'href="{f}#', f'href="{u.rstrip("/") or ""}#' if u != "/" else 'href="/#')
        c = c.replace(f'href="{f}"', f'href="{u}"')
    # assets to absolute
    c = re.sub(r'(src|href)="(img/|fonts/|site\.css|site\.js|photos\.js|favicon|apple-touch)', r'\1="/\2', c)
    c = re.sub(r'content="img/', f'content="{SITE}/img/', c)
    url = SITE + LIVE_URLS.get(name, "/")
    extra = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<meta name="twitter:card" content="summary_large_image">\n' + GTAG
    c = c.replace("</head>", extra + "</head>", 1)
    c = re.sub(r'(src|href|content)="((?:https://mauseone\.com)?/(?:img/[^"?]+\.jpg|site\.css|site\.js|photos\.js))"', lambda m: f'{m.group(1)}="{m.group(2)}?v={VER}"', c)
    c = c.replace(f'<script src="/photos.js?v={VER}"></script>', f'<script>window.ASSET="/";window.V="{VER}"</script>\n<script src="/photos.js?v={VER}"></script>', 1)
    return c

if MODE == "preview":
    for name, content in pages.items():
        open(name, "w").write(content)
else:
    import shutil
    os.makedirs(OUT, exist_ok=True)
    for name, content in pages.items():
        dest = os.path.join(OUT, LIVE_PATHS[name]); os.makedirs(os.path.dirname(dest) or OUT, exist_ok=True)
        open(dest, "w").write(to_live(name, content))
    for f in ["site.css", "site.js", "favicon.ico", "favicon-32.png", "apple-touch-icon.png"]:
        shutil.copy(f, os.path.join(OUT, f))
    for d in ["img", "fonts"]:
        shutil.copytree(d, os.path.join(OUT, d), dirs_exist_ok=True)
    # sitemap with images, robots
    urls = []
    for name, u in LIVE_URLS.items():
        if name == "thanks.html": continue
        imgs = []
        if name == "work.html": imgs = PHOTOS
        elif name.startswith("series-"): k = name[7:-5]; imgs = [p for p in PHOTOS+EXTRAS if k in p["series"]]
        im = "".join(f"<image:image><image:loc>{SITE}/img/{p['id']}.jpg</image:loc></image:image>" for p in imgs)
        urls.append(f"<url><loc>{SITE}{u}</loc>{im}</url>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(urls) + "</urlset>\n")
    open(os.path.join(OUT, "_redirects"), "w").write("/journal /notes 301\n/journal/ /notes 301\n/coffee /about#coffee 301\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print("built", len(pages), "pages", "(" + MODE + ")")
