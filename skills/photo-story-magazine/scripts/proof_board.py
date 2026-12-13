"""Make a local contact sheet of cover studies and spread pairs."""
import argparse
import json
from html import escape
from pathlib import Path

CSS = """
body{background:#e8e6df;color:#263b35;margin:4vw auto;width:90%;max-width:1120px;font:15px/1.65 system-ui}
header,section{display:grid;gap:2vw;grid-template-columns:repeat(3,minmax(0,1fr))}
article{aspect-ratio:3/4;position:relative;overflow:hidden;background:#fffaf0;font-family:SimSun,serif}
img{width:100%;height:100%;object-fit:cover;display:block}
article img{position:absolute;inset:0}
b,strong{position:absolute;left:7%;font-size:clamp(18px,4vw,52px);line-height:1.1}
b{top:6%}strong{bottom:7%;font-size:clamp(14px,2.5vw,32px)}
.field strong{background:#173d36;color:white;padding:.25em .45em}
.album img{inset:24% 7%;width:86%;height:54%;object-fit:contain}
.album strong{left:auto;right:7%}
.film{background:#142e2b;color:#f4e9ce}
.film img{top:32%;height:40%}
.film b{font-size:clamp(15px,2.5vw,32px)}
.film strong{letter-spacing:.2em}
section{margin-top:3em}figure{margin:0}
.pair{display:flex;aspect-ratio:3/2;background:#fffaf0}
.pair img{width:50%;object-fit:contain}
figcaption{padding-top:.6em}
i{display:inline-block;height:6px;background:#ae512f;margin-right:8px}
i+i{background:#417968}
@media(max-width:640px){header,section{grid-template-columns:1fr}b{font-size:12vw}strong{font-size:7vw}}
"""

def render(plan, root):
    def photo(name):
        path = (root / name).resolve(strict=True)
        if not path.is_file() or path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError(f"Unsupported photo: {name}")
        return f'<img alt="" src="{escape(path.as_uri())}">'

    def meter(value):
        if type(value) is not int or not 1 <= value <= 5:
            raise ValueError("Intensity and density must be integers from 1 to 5")
        return f'<i style="width:{value * 8}%"></i>'

    title, issue = escape(plan["name"]), escape(plan["title"])
    covers = plan["covers"]
    if not 1 <= len(covers) <= 3 or not plan["spreads"]:
        raise ValueError("Supply 1–3 covers and at least one spread")
    out = [f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{issue}</title><style>{CSS}</style>',
           f'<h2>{title}　/　{issue}</h2><header>']
    for style, name in zip(("field", "album", "film"), covers):
        out.append(f'<article class="{style}">{photo(name)}<b>{title}</b><strong>{issue}</strong></article>')
    out.append('</header><p>构图试样　/　橙色为视觉强度，绿色为文字密度</p><section>')
    history = []
    for number, item in enumerate(plan["spreads"], 1):
        values = item["intensity"], item["density"]
        bars = "".join(map(meter, values))
        history.append(values)
        note = " · 检查连续重复" if len(history) >= 3 and len(set(history[-3:])) == 1 else ""
        pair = photo(item["left"]) + photo(item["right"])
        out.append(f'<figure><div class="pair">{pair}</div><figcaption>{bars}<br>{number:02}　{escape(item["beat"])}{note}</figcaption></figure>')
    return "".join(out) + "</section>"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    data = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    html = render(data, args.plan.parent)
    target = args.plan.with_suffix(".proof.html")
    target.write_text(html, encoding="utf-8")
    print(target)
