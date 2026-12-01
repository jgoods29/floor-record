"""Turn a built site page into one Design-canvas artboard: every element carries its own inline styles, so the
owner can click any piece on the canvas and change its words, colors, size and spacing."""
import asyncio, json, sys, re
from playwright.async_api import async_playwright
JS = r'''
() => {
  const SKIP = /^(--|transition|animation|cursor|will-change|pointer-events|scroll-|outline|-webkit-tap|-webkit-font-smoothing|-webkit-text-size-adjust|appearance|-webkit-appearance|user-select|content$|z-index|inset-|block-size|inline-size|min-block|min-inline|max-block|max-inline|touch-action|accent-color|caret-color|text-rendering|font-feature|font-kerning|font-optical|font-variant|font-stretch|font-variation|font-synthesis|text-size-adjust|overflow-anchor|unicode-bidi|direction|overscroll|scrollbar)/;
  const STATE = /:(hover|focus|focus-visible|focus-within|active|visited|target|checked|disabled|placeholder-shown)|::|:(before|after)\b/;
  const rules = [];
  const walk = (list) => { for (const r of list) {
    if (r.type === 1) rules.push(r);
    else if (r.type === 4) { try { if (window.matchMedia(r.conditionText || r.media.mediaText).matches) walk(r.cssRules); } catch (e) {} }
    else if (r.cssRules) walk(r.cssRules);
  } };
  for (const s of document.styleSheets) { try { walk(s.cssRules); } catch (e) {} }
  const split = (sel) => { const out = []; let d = 0, cur = ''; for (const ch of sel) { if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && d === 0) { out.push(cur); cur = ''; } else cur += ch; } out.push(cur); return out.map(s => s.trim()).filter(Boolean); };
  const parsed = rules.map(r => ({ parts: split(r.selectorText).filter(p => !STATE.test(p)), props: Array.from(r.style) })).filter(r => r.parts.length);
  // 1. drop what is not on screen
  document.querySelectorAll('body script,noscript,template,[hidden],.sr,.skip').forEach(e => e.remove());
  document.querySelectorAll('details:not([open])').forEach(d => { Array.from(d.children).forEach(c => { if (c.tagName !== 'SUMMARY') c.remove(); }); });
  let again = true;
  while (again) { again = false; document.body.querySelectorAll('*').forEach(e => { if (e.isConnected && !e.closest('svg') && getComputedStyle(e).display === 'none') { e.remove(); again = true; } }); }
  // 2. generated decorations become real elements
  document.body.querySelectorAll('*').forEach(e => { if (e.closest('svg')) return; for (const [ps, where] of [['::before', 'afterbegin'], ['::after', 'beforeend']]) {
    const cs = getComputedStyle(e, ps); const c = cs.content; if (!c || c === 'none' || c === 'normal') continue; if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') continue;
    const sp = document.createElement('span'); sp.setAttribute('data-gen', '1'); sp.textContent = c.replace(/^"|"$/g, '').replace(/\\"/g, '"');
    const keep = ['display','position','left','right','top','bottom','width','height','background-color','border-radius','margin-right','margin-left','color','font-weight','font-size'];
    sp.setAttribute('data-style', keep.map(k => k + ': ' + cs.getPropertyValue(k)).join('; ')); e.insertAdjacentElement(where, sp);
  } });
  // 3. write each element's own styles onto it
  const els = [document.body, ...document.body.querySelectorAll('*')];
  const plan = new Map();
  for (const e of els) {
    if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue;
    if (e.hasAttribute('data-gen')) { plan.set(e, e.getAttribute('data-style')); continue; }
    const names = new Set();
    for (const r of parsed) { let hit = false; for (const p of r.parts) { try { if (e.matches(p)) { hit = true; break; } } catch (x) {} } if (hit) r.props.forEach(n => names.add(n)); }
    const own = e.getAttribute('style') || '';
    for (const n of Array.from(e.style)) names.add(n);
    const cs = getComputedStyle(e); const out = [];
    for (const n of names) { if (SKIP.test(n)) continue; let v = cs.getPropertyValue(n); if (!v) continue;
      if (n === 'position' && (v === 'sticky' || v === 'fixed')) v = 'relative';
      if ((n === 'top' || n === 'left' || n === 'right' || n === 'bottom') && (cs.position === 'sticky' || cs.position === 'fixed')) continue;
      out.push(n + ': ' + v); }
    plan.set(e, out.join('; '));
  }
  for (const [e, st] of plan) { if (st) e.setAttribute('style', st); else e.removeAttribute('style'); }
  // 4. tidy attributes and links
  for (const e of els) { for (const a of Array.from(e.attributes)) { const n = a.name; if (n === 'class' || n.startsWith('data-') || n.startsWith('on') || n === 'aria-controls' || n === 'aria-labelledby' || n === 'aria-describedby' || n === 'autocomplete' || n === 'novalidate') e.removeAttribute(n); }
    if (e.tagName === 'A' && e.hasAttribute('href')) e.setAttribute('href', new URL(e.getAttribute('href'), 'https://floortherecord.com' + location.pathname).href.replace('http://localhost:8765', 'https://floortherecord.com'));
    if (e.tagName === 'FORM') e.removeAttribute('action'); }
  const b = document.body; const h = Math.ceil(document.documentElement.scrollHeight);
  const bc = getComputedStyle(b); const base = ['font-family','font-size','line-height','color','background-color','font-weight','-webkit-font-smoothing'].map(k => k + ': ' + bc.getPropertyValue(k)).join('; ');
  return { html: b.innerHTML, body: base, h };
}
'''
PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Inter+Tight:wght@600;700;800&display=swap" rel="stylesheet">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: {w}px; min-height: {h}px; box-sizing: border-box; overflow: hidden; {body}">
{html}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
async def main(jobs):
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, title, path, w in jobs:
            pg = await b.new_page(viewport={"width": w, "height": 900})
            await pg.goto("http://localhost:8765/" + path, wait_until="load"); await pg.wait_for_timeout(500)
            r = await pg.evaluate(JS)
            html = r["html"].replace("{{", "{ {").replace("}}", "} }")
            body = r["body"].replace('"', "'")
            out = PAGE.format(title=title, w=w, h=r["h"], body=body, html=html)
            open(f"/home/claude/sitecanvas/project/{name}.dc.html", "w").write(out)
            res[name] = {"w": w, "h": r["h"], "title": title, "kb": len(out) // 1024}
            await pg.close()
        await b.close()
    json.dump(res, open("/home/claude/sitecanvas-tools/sizes.json", "w"), indent=1); print(json.dumps(res, indent=1))
import sys
ALL = [("Main", "Home Page", "", 1280), ("HomePhone", "Home Page On A Phone", "", 390), ("Vote", "A Vote Page", "votes/2026-317/", 1280),
       ("Member", "A Member Page", "members/J000289/", 1280), ("Bill", "A Bill Page", "bills/hr-11142/", 1280)]
JOBS = [j for j in ALL if not sys.argv[1:] or j[0] in sys.argv[1:]]
asyncio.run(main(JOBS))
