"""Builds a review page (Dutch) that shows every product page and listing image.
Output: showcase/ (index.html + jpg images). Usage: python3 build/build-showcase.py
"""
import html
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "showcase"
IMG = OUT / "img"
IMG.mkdir(parents=True, exist_ok=True)
for f in IMG.glob("*"):
    f.unlink()

pdf = ROOT / "product" / "Talk-Your-Bills-Down-Playbook-US-Letter.pdf"
subprocess.run(["pdftoppm", "-r", "110", "-jpeg", "-jpegopt", "quality=82", str(pdf), str(IMG / "page")],
               check=True, stderr=subprocess.DEVNULL)
pages = sorted(IMG.glob("page-*.jpg"))

etsy = []
for p in sorted((ROOT / "etsy" / "images").glob("*.png")):
    im = Image.open(p).convert("RGB").resize((1500, 1125), Image.LANCZOS)
    out = IMG / (p.stem + ".jpg")
    im.save(out, quality=84)
    etsy.append(out)

picker = (ROOT / "src" / "country-picker.html").read_text()
listing = (ROOT / "etsy" / "listing.md").read_text()
desc = listing.split("## Description")[1].split("```")[1].strip()

page_names = ["Cover", "Start here", "Contents", "Why calling works", "Bill Snapshot", "How much do you need?",
              "Leverage Sheet", "Reach the right person", "Script A", "Script B", "Script C", "Script D", "Scripts E & F", "Scripts G & H",
              "Comebacks part 1", "Comebacks part 2", "Chat & email", "Switch safely", "Country notes", "Call Log", "Scoreboard & calendar",
              "Cheat cards", "Back page"]

pages_html = "".join(
    f'<figure><img src="img/{p.name}" alt="Page {i+1}" loading="lazy"><figcaption>{i+1} · {html.escape(page_names[i] if i < len(page_names) else "")}</figcaption></figure>'
    for i, p in enumerate(pages))
etsy_html = "".join(f'<img src="img/{p.name}" alt="Etsy image {i+1}" loading="lazy">' for i, p in enumerate(etsy))

doc = f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Talk Your Bills Down: productvoorbeeld</title>
<meta name="claude:search" content="Review page for a digital Etsy product: a 21-page English playbook with call scripts to lower internet and phone bills, plus a savings tracker spreadsheet. Shows the product pages, the Etsy listing images, pricing and launch plan in Dutch. Looks like a product launch brief in deep green and gold.">
<link rel="artifact-thumbnail" href="img/01-hero.jpg">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0d1a15);--ink:light-dark(#1b1f1d,#e8efe9);--mut:light-dark(#5b6660,#a9b8b0);--card:light-dark(#f2f8f5,#15271f);--line:light-dark(#d6dfda,#284238);--g:#0b3b2e;--g5:light-dark(#1f8a63,#5fd09f);--gold:#f2b705}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
header{{background:var(--g);color:#fff}}
.wrap{{max-width:1240px;margin:0 auto;padding:0 20px}}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:36px;align-items:center;padding:44px 20px 48px}}
h1{{font-size:clamp(32px,5vw,50px);line-height:1.05;margin:0 0 14px;font-weight:800;letter-spacing:-.02em}}
.hero p{{color:#cfe7db;font-size:18px;margin:0 0 20px;max-width:34em}}
.hero img{{width:100%;border-radius:12px;box-shadow:0 20px 50px rgba(0,0,0,.35);display:block}}
.facts{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:8px}}
.facts div{{border-top:2px solid #2e6d57;padding-top:8px;color:#cfe7db;font-size:14px}}
.facts b{{display:block;color:var(--gold);font-size:26px;line-height:1.1}}
nav{{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:5}}
nav .wrap{{display:flex;gap:6px;overflow-x:auto;padding:10px 20px}}
nav a{{flex:none;padding:8px 14px;border-radius:30px;color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;background:var(--card)}}
section{{padding:40px 0;border-bottom:1px solid var(--line)}}
h2{{font-size:clamp(26px,3.4vw,36px);line-height:1.1;margin:0 0 8px;color:var(--g5)}}
.lead{{color:var(--mut);max-width:46em;margin:0 0 22px}}
.pages{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:22px}}
figure{{margin:0}}
figure img{{width:100%;display:block;border-radius:6px;box-shadow:0 6px 22px rgba(0,0,0,.18);border:1px solid var(--line);cursor:zoom-in}}
figcaption{{font-size:14px;color:var(--mut);margin-top:8px;font-weight:600}}
.etsy{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px}}
.etsy img{{width:100%;border-radius:10px;display:block;border:1px solid var(--line);cursor:zoom-in}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}
.card{{background:var(--card);border-radius:14px;padding:20px 22px}}
.card h3{{margin:0 0 6px;font-size:19px}}
.card p,.card li{{color:var(--mut);font-size:15px}}
.big{{font-size:40px;font-weight:800;color:var(--g5);line-height:1}}
pre{{background:var(--card);border-radius:12px;padding:18px;white-space:pre-wrap;font:14px/1.5 ui-monospace,Menlo,monospace;overflow-x:auto}}
button{{font:600 15px Inter,sans-serif;background:var(--g);color:#fff;border:0;border-radius:30px;padding:12px 20px;min-height:44px;cursor:pointer}}
button:focus-visible,nav a:focus-visible{{outline:3px solid var(--gold);outline-offset:2px}}
ol.steps{{padding-left:20px}} ol.steps li{{margin-bottom:8px}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
td,th{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line)}}
#zoom{{position:fixed;inset:0;background:rgba(0,0,0,.88);display:none;align-items:flex-start;justify-content:center;overflow:auto;z-index:20;padding:20px;cursor:zoom-out}}
#zoom img{{max-width:min(1100px,100%);width:100%;border-radius:6px}}
#zoom.on{{display:flex}}
footer{{padding:30px 0 50px;color:var(--mut);font-size:14px}}
@media(max-width:800px){{.hero{{grid-template-columns:1fr}}}}
</style></head><body>
<header><div class="wrap hero">
<div><h1>Talk Your Bills Down</h1>
<p>Een Engelstalig digitaal product voor Etsy: letterlijke belscripts waarmee mensen in de VS, het VK, Canada en Australië hun internet-, mobiele- en tv-rekening omlaag praten. Inclusief een spreadsheet die de besparing bijhoudt.</p>
<div class="facts"><div><b>23</b>pagina's PDF, in Letter én A4</div><div><b>12</b>belscripts + 18 tegenwerpingen</div><div><b>$14,99</b>voorgestelde prijs</div></div></div>
<img src="img/01-hero.jpg" alt="Etsy hero image of the product">
</div></header>
<nav><div class="wrap"><a href="#land">Kies je land</a><a href="#pages">Product</a><a href="#etsy">Etsy-foto's</a><a href="#tracker">Spreadsheet</a><a href="#listing">Listing-tekst</a><a href="#tests">Tests</a><a href="#launch">Lanceren</a></div></nav>
<main class="wrap">
<section id="land"><h2>Kies je land</h2><p class="lead">Zo ziet de koper het keuzemenu: kies een land en de valuta, het printformaat, het voorbeeldscript, de rechten en de klachtroute passen zich aan. De teksten zijn in het Engels, net als het product.</p>{picker}</section>
<section id="pages"><h2>Het product: alle 23 pagina's</h2><p class="lead">Dit krijgt de koper als PDF. Tik op een pagina om hem groot te bekijken.</p><div class="pages">{pages_html}</div></section>
<section id="etsy"><h2>De 7 Etsy-productfoto's</h2><p class="lead">Klaar om te uploaden, in 3000×2250 pixels. De eerste is de thumbnail die kopers in de zoekresultaten zien.</p><div class="etsy">{etsy_html}</div></section>
<section id="tracker"><h2>De spreadsheet</h2><p class="lead">Werkt in Excel en Google Sheets. Getest in LibreOffice met testgegevens: alle formules rekenen correct.</p>
<div class="grid">
<div class="card"><h3>My Bills</h3><p>Oude en nieuwe prijs per rekening. De besparing per maand en per jaar wordt automatisch berekend, net als de datum waarop je moet bellen.</p></div>
<div class="card"><h3>Herinneringen</h3><p>Per rekening verschijnt automatisch "OK", "Call in 12 days", "Call now" of "Deal ended: call now", met kleuren.</p></div>
<div class="card"><h3>Dashboard</h3><p>Totale besparing, aantal gewonnen rekeningen, calls die eraan komen en een grafiek per categorie.</p></div>
<div class="card"><h3>Call Log</h3><p>Met keuzelijsten: welk script, of het schriftelijk is bevestigd, en wat de volgende stap is.</p></div>
</div></section>
<section id="listing"><h2>Etsy-listing</h2><p class="lead">Titel (127 tekens), 13 tags en beschrijving staan klaar in <code>etsy/listing.md</code>. Dit is de beschrijving:</p>
<p><button id="copy" type="button">Kopieer beschrijving</button> <span id="copied" class="lead"></span></p>
<pre id="desc">{html.escape(desc)}</pre></section>
<section id="tests"><h2>Wat er getest is</h2>
<div class="grid">
<div class="card"><div class="big">0</div><h3>opmaakfouten</h3><p>Een automatische controle op alle pagina's, in beide formaten: geen tekst buiten de pagina, alle verwijzingen kloppen.</p></div>
<div class="card"><div class="big">0</div><h3>formulefouten</h3><p>De spreadsheet is doorgerekend met testgegevens voor besparing, totalen, herinneringen en dashboard.</p></div>
<div class="card"><div class="big">2</div><h3>nagespeelde gesprekken</h3><p>Een aparte AI-tester speelde een strenge Amerikaanse internetprovider en een Britse mobiele provider. De gaten in de scripts zijn gedicht.</p></div>
<div class="card"><div class="big">dec 2026</div><h3>feiten gecontroleerd</h3><p>De Ofcom-regels, modemhuur in de VS, Lifeline, klachteninstanties per land, Consumer Reports.</p></div>
</div></section>
<section id="launch"><h2>Lanceren: wat jij nog moet doen</h2>
<ol class="steps">
<li>Bekijk de PDF en de foto's hierboven, en zeg wat je anders wilt.</li>
<li>Open een Etsy-verkopersaccount (etsy.com/sell).</li>
<li>Maak een digitale listing: upload de 7 foto's en 3 bestanden, en plak de titel, tags en beschrijving.</li>
<li>Prijs $14,99, met de eerste 2 weken 30% launch-korting.</li>
<li>Schrijf je in bij de KvK als je structureel gaat verkopen, en check de btw met een boekhouder.</li>
<li>Promoot via Pinterest en korte video's. Ideeën staan in LEES-MIJ.md.</li>
</ol>
<table><tr><th>Per verkoop van $14,99</th><th></th></tr><tr><td>Etsy-kosten (ongeveer)</td><td>−$2,50</td></tr><tr><td><b>Netto</b></td><td><b>≈ $12,50</b></td></tr><tr><td>2 verkopen per dag</td><td>≈ $750 per maand</td></tr></table>
<p class="lead" style="margin-top:12px">Rekenvoorbeeld, geen belofte. Alle bestanden staan in de map <code>talk-your-bills-down/</code> op de GitHub-branch <code>claude/beautiful-cray-18djo3</code>.</p>
</section>
</main>
<footer class="wrap">Talk Your Bills Down · productvoorbeeld · gemaakt in december 2026</footer>
<div id="zoom" role="dialog" aria-label="Enlarged image"><img alt=""></div>
<script>
{{
const z=document.getElementById('zoom'),zi=z.querySelector('img');
document.querySelectorAll('figure img,.etsy img').forEach(i=>i.addEventListener('click',()=>{{zi.src=i.src;zi.alt=i.alt;z.classList.add('on');z.scrollTop=0}}));
z.addEventListener('click',()=>z.classList.remove('on'));
addEventListener('keydown',e=>{{if(e.key==='Escape')z.classList.remove('on')}});
document.getElementById('copy').addEventListener('click',async()=>{{const m=document.getElementById('copied');try{{await navigator.clipboard.writeText(document.getElementById('desc').textContent);m.textContent='Gekopieerd'}}catch(e){{m.textContent='Kopiëren lukte niet; selecteer de tekst handmatig.'}}}});
}}
</script>
</body></html>"""
(OUT / "index.html").write_text(doc)
print("wrote", OUT / "index.html", len(pages), "pages", len(etsy), "etsy images")
