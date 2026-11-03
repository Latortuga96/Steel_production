"""Render the complete local Reveal deck and create review artefacts.

Requires installed Chrome and Python Playwright, PyMuPDF and Pillow.
Produces the final PDF, 1600x900 slide previews, contact sheets and QA JSON.
"""

import json
import math
from pathlib import Path

import pymupdf as fitz
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1]
REVIEW = HERE / "review"
SLIDES = REVIEW / "slides"
SLIDES.mkdir(parents=True, exist_ok=True)
errors = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 900})
    page.on("pageerror", lambda e: errors.append(str(e)))
    # No typeset equations in this deck; avoid a remote MathJax startup delay.
    page.route("https://cdn.jsdelivr.net/**", lambda route: route.abort())
    page.goto((HERE / "slides.html").as_uri() + "?print-pdf", wait_until="networkidle")
    page.wait_for_function("typeof Reveal !== 'undefined' && Reveal.isReady()")
    page.evaluate("document.fonts.ready")
    page.wait_for_function("document.querySelectorAll('.pdf-page').length > 0")
    state = page.evaluate(r"""() => {
      const slides = [...document.querySelectorAll('.slides section.slide')];
      const missing = [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i=>i.src);
      const ids = new Set(slides.map(s=>s.id));
      const badLinks = [...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1 && !ids.has(h.replace(/^#\/?/,'')));
      const overflow = [];
      slides.forEach((s,i)=> {
        const bounds=s.closest('.pdf-page').getBoundingClientRect();
        for (const e of s.querySelectorAll('h2,p,img,table,.evidence-caption,.opening-meta,.opening-title,.discussion-title,blockquote')) {
          if(e.closest('aside.notes')) continue;
          const r=e.getBoundingClientRect();
          if(r.width && r.height && (r.left<bounds.left-2 || r.right>bounds.right+2 || r.top<bounds.top-2 || r.bottom>bounds.bottom+2))
            overflow.push({slide:i+1,tag:e.tagName,text:(e.innerText||e.alt||'').slice(0,100),rect:{left:r.left-bounds.left,right:r.right-bounds.left,top:r.top-bounds.top,bottom:r.bottom-bounds.top},page:{width:bounds.width,height:bounds.height}});
        }
      });
      return {source_slides:slides.length,main_slides:slides.filter(s=>s.classList.contains('final-main')).length,print_pages:document.querySelectorAll('.pdf-page').length,missing_images:missing,broken_internal_links:badLinks,overflow};
    }""")
    page.pdf(
        path=str(HERE / "slides-preview.pdf"), print_background=True, prefer_css_page_size=True
    )
    browser.close()

document = fitz.open(HERE / "slides-preview.pdf")
outside = []
for i, page in enumerate(document):
    pix = page.get_pixmap(matrix=fitz.Matrix(1600 / page.rect.width, 1600 / page.rect.width))
    pix.save(SLIDES / f"slide-{i + 1:02}.png")
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                r = fitz.Rect(span["bbox"])
                if (
                    r.x0 < -1
                    or r.y0 < -1
                    or r.x1 > page.rect.width + 1
                    or r.y1 > page.rect.height + 1
                ):
                    outside.append({"slide": i + 1, "text": span["text"], "bbox": list(r)})


def contact(numbers, target, columns=4):
    width, height, label = 400, 225, 26
    canvas = Image.new(
        "RGB", (columns * width, math.ceil(len(numbers) / columns) * (height + label)), "#ece8df"
    )
    draw = ImageDraw.Draw(canvas)
    for j, number in enumerate(numbers):
        x, y = (j % columns) * width, (j // columns) * (height + label)
        with Image.open(SLIDES / f"slide-{number:02}.png") as im:
            im.thumbnail((width, height))
            canvas.paste(im.convert("RGB"), (x, y + label))
        draw.text((x + 10, y + 6), f"{number:02}", fill="#141b2d")
    canvas.save(target)


contact(list(range(1, state["main_slides"] + 1)), REVIEW / "main-contact-sheet.png")
for k, start in enumerate(range(1, len(document) + 1, 12), 1):
    contact(
        list(range(start, min(start + 12, len(document) + 1))), REVIEW / f"all-contact-{k:02}.jpg"
    )
result = {
    **state,
    "pdf_pages": len(document),
    "browser_errors": errors,
    "pdf_text_outside_page": outside,
    "preview_resolution": "1600 x 900",
    "review_status": "Visual inspection required in addition to these checks.",
}
(REVIEW / "layout_qa.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))
assert state["source_slides"] == len(document) == state["print_pages"]
assert state["main_slides"] == 17
assert not errors and not state["missing_images"] and not state["broken_internal_links"]
assert not outside and not state["overflow"], "Inspect layout_qa.json and fix overflows."
