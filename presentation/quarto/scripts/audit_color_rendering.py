"""Verify local HTML palette under light/dark preferences in Chromium.

This does not claim Firefox verification. Native Firefox UI inspection is
unavailable in the current computer-use session.
"""

import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1]


def contrast(foreground, background):
    def luminance(rgb):
        channels = [int(v) / 255 for v in re.findall(r"\d+", rgb)[:3]]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return sum(a * b for a, b in zip(linear, [0.2126, 0.7152, 0.0722]))
    first, second = sorted([luminance(foreground), luminance(background)])
    return (second + 0.05) / (first + 0.05)


results = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for scheme in ["light", "dark"]:
        page = browser.new_page(viewport={"width": 1600, "height": 900}, color_scheme=scheme)
        page.route("https://cdn.jsdelivr.net/**", lambda route: route.abort())
        page.goto((HERE / "slides.html").as_uri(), wait_until="networkidle")
        page.wait_for_function("typeof Reveal !== 'undefined' && Reveal.isReady()")
        page.evaluate("document.fonts.ready")
        page.evaluate("Reveal.configure({transition:'none'}); Reveal.slide(11)")
        state = page.evaluate("""() => {
          const style=e=>getComputedStyle(e);
          const body=style(document.body);
          const panels=[...document.querySelectorAll('.annual-extension-breakdown > div')].map(e=>({
            role:e.className,background:style(e).backgroundColor,
            text:style(e.querySelector('p')).color,label:style(e.querySelector('span')).color,
            value:style(e.querySelector('strong')).color,valueSize:parseFloat(style(e.querySelector('strong')).fontSize)
          }));
          const bars=[...document.querySelectorAll('.annual-compare-track > div')].map(e=>({background:style(e).backgroundColor,text:style(e.querySelector('strong')).color}));
          const axis=document.querySelector('.annual-compare-axis span:last-child');
          return {scheme:body.colorScheme,body:body.backgroundColor,panels,bars,axis:{text:axis.textContent,whiteSpace:style(axis).whiteSpace,height:axis.getBoundingClientRect().height,fontSize:parseFloat(style(axis).fontSize)}};
        }""")
        assert state["scheme"] == "light" and state["body"] == "rgb(247, 245, 240)"
        assert state["axis"]["whiteSpace"] == "nowrap" and state["axis"]["height"] < 1.6 * state["axis"]["fontSize"]
        assert len({row["background"] for row in state["panels"]}) == 3
        for panel in state["panels"]:
            panel["text_contrast"] = round(contrast(panel["text"], panel["background"]), 2)
            panel["label_contrast"] = round(contrast(panel["label"], panel["background"]), 2)
            panel["value_contrast"] = round(contrast(panel["value"], panel["background"]), 2)
            assert panel["text_contrast"] >= 4.5 and panel["label_contrast"] >= 4.5
            assert panel["value_contrast"] >= (3 if panel["valueSize"] >= 24 else 4.5)
        for bar in state["bars"]:
            bar["text_contrast"] = round(contrast(bar["text"], bar["background"]), 2)
            assert bar["text_contrast"] >= 4.5
        page.screenshot(path=str(HERE / f"review/annual-html-{scheme}.png"))
        results.append({"system_preference": scheme, **state})
        page.close()
    browser.close()
assert results[0]["panels"] == results[1]["panels"]
report = {"status": "passed", "browser": "installed Chrome / Chromium", "firefox_tested": False, "firefox_limit": "Computer-use tool stopped native browser inspection because URL-policy enforcement is unsupported for Firefox", "checks": results}
(HERE / "review/color_rendering_qa.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
