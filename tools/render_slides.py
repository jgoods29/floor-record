"""Turn a social post script into Instagram pictures.

    python3 tools/render_slides.py social/stock_trading_post_example.py out/ 2

The last number is the size: 1 = 1080x1350 (drafts), 2 = 2160x2700 (what the owner posts), 4 = 4320x5400 (master copy).
Pictures are numbered in slide order. PNG only: no JPEG and no sharpening (see STYLE.md).
Needs: pip install playwright && playwright install chromium, and npm (the fonts are fetched once into ~/.cache).
The script also prints, for each slide, its height (should be 1350) and anything that pokes past the right margin.
"""
import importlib.util, pathlib, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

script, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
scale = int(sys.argv[3]) if len(sys.argv) > 3 else 2
out.mkdir(parents=True, exist_ok=True)
fonts = pathlib.Path.home() / ".cache" / "ftr-fonts"
if not (fonts / "node_modules" / "@fontsource" / "inter-tight").exists():
    fonts.mkdir(parents=True, exist_ok=True)
    subprocess.run(["npm", "install", "--silent", "--prefix", str(fonts), "@fontsource/inter", "@fontsource/inter-tight"], check=True)
nm = fonts / "node_modules" / "@fontsource"
faces = "".join(f'@font-face{{font-family:"Inter";font-weight:{w};src:url(file://{nm}/inter/files/inter-latin-{w}-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+2000-206F}}' for w in (400, 500, 600, 700, 800))
faces += "".join(f'@font-face{{font-family:"Inter Tight";font-weight:{w};src:url(file://{nm}/inter-tight/files/inter-tight-latin-{w}-normal.woff2) format("woff2")}}' for w in (600, 700, 800, 900))

sys.path.insert(0, str(script.parent))
spec = importlib.util.spec_from_file_location("post", script); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
slides = mod.SLIDES if isinstance(mod.SLIDES, dict) else mod.SLIDES()
crisp = getattr(mod, "crisp", lambda h: h)
work = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width": 1080, "height": 1350}, device_scale_factor=scale)
    for i, (key, (title, label, body)) in enumerate(slides.items(), 1):
        s = crisp(mod.page(title, label, body)); inner = s[s.index("</helmet>") + 9:s.index("</x-dc>")]
        f = work / f"{key}.html"; f.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;-webkit-font-smoothing:antialiased}}{faces}</style>{inner}')
        pg = ctx.new_page(); pg.goto(f"file://{f}"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
        chk = pg.evaluate("(()=>{const r=document.body.firstElementChild;const bad=[];r.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect();if(b.width>0&&b.width<1080&&b.right>1017&&!e.closest('[aria-hidden]'))bad.push((e.innerText||e.tagName).slice(0,30)+' ends at '+Math.round(b.right))});return [document.documentElement.scrollHeight,bad.slice(0,5)]})()")
        name = f"{i:02d}-{key}.png"; pg.screenshot(path=str(out / name), type="png"); print(name, "height", chk[0], "past the margin:", chk[1] or "nothing")
    b.close()
