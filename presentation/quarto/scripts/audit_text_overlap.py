"""Report candidate DOM intersections; inspect glyphs before calling them overlaps.

External SVG interiors are not inspected by this check. They require visual review.
"""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width":1600,"height":900})
    page.route("https://cdn.jsdelivr.net/**", lambda route: route.abort())
    page.goto((here / "slides.html").as_uri() + "?print-pdf", wait_until="networkidle")
    page.wait_for_function("typeof Reveal !== 'undefined' && Reveal.isReady()")
    page.evaluate("document.fonts.ready")
    result = page.evaluate("""() => {
      const hits=[];
      const slides=[...document.querySelectorAll('.slides section.slide')];
      for (const [i,s] of slides.entries()) {
        const rects=[];
        const walk=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);
        let n;
        while(n=walk.nextNode()) {
          if(!n.textContent.trim() || n.parentElement.closest('aside.notes,script,style,svg')) continue;
          const range=document.createRange();range.selectNodeContents(n);
          for(const r of range.getClientRects()) if(r.width>2 && r.height>2)
            rects.push({node:n,x:r.x,y:r.y,right:r.right,bottom:r.bottom,text:n.textContent.trim().slice(0,90)});
        }
        const images=[...s.querySelectorAll('img')].map(e=>({e,r:e.getBoundingClientRect()}));
        for(let a=0;a<rects.length;a++) {
          const r=rects[a];
          for(let b=a+1;b<rects.length;b++) {
            const q=rects[b];if(r.node===q.node)continue;
            const w=Math.min(r.right,q.right)-Math.max(r.x,q.x);
            const h=Math.min(r.bottom,q.bottom)-Math.max(r.y,q.y);
            if(w>2 && h>2) hits.push({slide:i+1,type:'text/text',a:r.text,b:q.text,width:w,height:h});
          }
          for(const {e,r:q} of images) {
            const w=Math.min(r.right,q.right)-Math.max(r.x,q.x);
            const h=Math.min(r.bottom,q.bottom)-Math.max(r.y,q.y);
            if(w>2 && h>2) hits.push({slide:i+1,type:'text/image',a:r.text,b:e.alt,width:w,height:h});
          }
        }
      }
      return {slides_checked:slides.length,minimum_intersection_pixels:2,scope:'DOM text fragments against other text fragments and image element boxes; SVG interiors checked visually',intersections:hits};
    }""")
    browser.close()
(here / "review/overlap_qa.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(json.dumps(result,indent=2))
