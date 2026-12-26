# Easy-Review. Copyright (C) 2026 @whysamik. GPL-3.0-only, with the added terms in NOTICE.txt.
"""python review_page.py cards.json review.html   The cards file is described in SKILL.md.

Builds one self-contained page. File paths are relative to cards.json. Anything wrong is listed and no page is written.
"""
import base64
import html
import io
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:
    Image = None                                                         # pictures then go in whole, as they are

KINDS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp", ".gif": "gif", ".svg": "svg+xml"}

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%(title)s</title><style>
:root{color-scheme:dark;accent-color:#d4a77c}*{box-sizing:border-box}
body{margin:0 auto;max-width:1240px;padding:32px 24px 110px;background:#171513;color:#f1ebe3;font:16px/1.5 system-ui,sans-serif}
h1{font-size:28px;margin:0}h2{font-size:21px;margin:44px 0 0}h3{font-size:18px;margin:0}p{margin:2px 0;max-width:80ch;color:#b9b0a5}p b{color:#f1ebe3}
section{padding:22px 0 26px;border-bottom:1px solid #38322c}.ask{display:flex;flex-wrap:wrap;gap:4px 26px;margin:8px 0}label{display:flex;gap:8px;align-items:center;padding:6px 0;cursor:pointer}input{width:18px;height:18px;margin:0}
textarea{width:100%%;min-height:70px;padding:10px;font:inherit;background:#0f0d0c;color:inherit;border:1px solid #5a5148;border-radius:8px}section textarea{display:none}.ask:has([value=Other]:checked)+textarea{display:block}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px;color:#b9b0a5;font-size:14px}.two>:only-child{grid-column:1/-1}.two pre{margin:4px 0;font:16px/1.5 system-ui,sans-serif;color:#f1ebe3;white-space:pre-wrap;overflow-wrap:anywhere}
button{font:inherit;cursor:pointer;color:inherit;background:none;border:1px solid #5a5148;border-radius:8px;padding:8px 16px}.pic{display:block;padding:0;border:0;margin-top:4px;cursor:zoom-in}.pic img{display:block;max-width:100%%;max-height:600px;border-radius:6px}
footer{position:fixed;inset:auto 0 0;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:center;padding:10px 16px;background:#0f0d0c}#copy{background:#d4a77c;color:#22180e;font-weight:600}[hidden]{display:none!important}
dialog{border:0;outline:0;padding:0;background:none;text-align:center;max-width:96vw;max-height:96vh}dialog::backdrop{background:#000d}dialog img{display:block;max-width:96vw;max-height:84vh;min-width:min(900px,96vw);object-fit:contain;cursor:pointer;margin-bottom:8px}
@media(max-width:760px){.two{grid-template-columns:1fr}}
</style><h1>%(title)s</h1>%(body)s
<footer><span id="count"></span><button id="fill">Fill the rest as you recommend</button><button id="copy">Copy my answer</button><textarea id="all" aria-label="My answer" readonly hidden></textarea></footer>
<dialog><img alt=""><span></span> <button>Close</button></dialog><script>
const $=(s,r=document)=>r.querySelector(s),cards=[...document.querySelectorAll("section")],title=$("h1").textContent,key="review:"+title;
const value=s=>$("input:checked",s)?.value,words=s=>$("textarea",s).value.trim().replace(/\\s+/g," ");
const choose=(s,v)=>{const i=[...s.querySelectorAll("input")].find(i=>i.value===v);if(i)i.checked=true};
function answer(){const keep=[],open=[],out=["Review: "+title];for(const s of cards){const v=value(s);
if(!v)open.push(s.id);else if(v==="Keep")keep.push(s.id);else out.push(`${s.id}. ${s.dataset.title} -> ${v==="Other"?words(s)||"Other (nothing written)":v}`)}
if(keep.length)out.push("Keep: "+keep.join(", "));if(open.length)out.push("Not answered: "+open.join(", "));return out.join("\\n")}
function show(){const n=cards.filter(value).length;$("#count").textContent=`${n} of ${cards.length} answered`;$("#fill").hidden=n===cards.length;
try{localStorage.setItem(key,JSON.stringify(cards.map(s=>[s.dataset.title,value(s),$("textarea",s).value])))}catch{}}
try{for(const[t,v,w]of JSON.parse(localStorage.getItem(key))||[]){const s=cards.find(s=>s.dataset.title===t);if(s){choose(s,v);$("textarea",s).value=w}}}catch{}
document.oninput=show;show();$("#fill").onclick=()=>{cards.filter(s=>!value(s)).forEach(s=>choose(s,s.dataset.say));show()};
$("#copy").onclick=async e=>{let done="Copied";try{await navigator.clipboard.writeText(answer())}catch{const a=$("#all");a.hidden=false;a.value=answer();a.select();if(!document.execCommand("copy"))done="Press Ctrl+C now"}
e.target.textContent=done;setTimeout(()=>e.target.textContent="Copy my answer",2500)};
const box=$("dialog"),big=$("img",box);let set,at;const turn=n=>{at=(at+n)%%set.length;big.src=set[at].src;$("span",box).textContent=set[at].alt+(set.length>1?", press the picture to flip":"")};
document.querySelectorAll(".pic").forEach(b=>b.onclick=()=>{set=[...b.closest(".two").querySelectorAll("img")];at=set.indexOf($("img",b));turn(0);box.showModal()});
big.onclick=()=>turn(1);$("button",box).onclick=()=>box.close();box.onclick=e=>{if(e.target===box)box.close()};
</script></html>"""


def is_picture(v):
    return len(v) < 300 and "\n" not in v and Path(v).suffix.lower() in KINDS


def around(d, w, h):
    """The box d with room around it to recognise the place; None, the whole picture, when that is most of it."""
    out = []
    for lo, hi, size in ((d[0], d[2], w), (d[1], d[3], h)):
        room = max(60, size * .06, (size * .65 - (hi - lo)) / 2)         # at least 65 % of each side stays
        lo, hi = lo - room, hi + room
        out.append((max(0, min(lo, size - (hi - lo))), min(size, max(hi, hi - lo))))
    (l, r), (t, m) = out
    return None if (r - l) * (m - t) > .6 * w * h else tuple(map(int, (l, t, r, m)))


def pictures(at, card, base, bad, warn):
    """Before and after as data URIs or text: [(caption, uri, None) or (caption, None, text)]."""
    shown = [(k, card[k]) for k in ("before", "after") if card.get(k)]
    files, out = {k: base / v for k, v in shown if is_picture(v)}, []
    missing = [f for f in files.values() if not f.is_file()]
    bad += [f"{at}: no file {f}" for f in missing]
    images = {k: Image.open(f) for k, f in files.items() if Image and not missing and f.suffix.lower() != ".svg"}
    still = {k: i.convert("RGB") for k, i in images.items() if not getattr(i, "is_animated", False)}
    box = card.get("crop")
    if box and not Image:
        bad.append(f"{at}: crop needs Pillow (pip install pillow)")
    elif box and any(not (len(box) == 4 and 0 <= box[0] < box[2] <= i.width and 0 <= box[1] < box[3] <= i.height) for i in still.values()):
        bad.append(f"{at}: crop {box} does not fit {[i.size for i in still.values()]} (left, top, right, bottom)")
    elif len(still) == 2:
        a, b = still.values()
        if a.size != b.size:
            warn.append(f"{at}: before is {a.size} and after {b.size}; shoot both the same way")
        else:
            changed = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
            if not changed:
                warn.append(f"{at}: before and after look the same")
            elif box is None:
                box = around(changed, *a.size)
    for k, v in shown:
        cap = "Before" if k == "before" else "After" if len(shown) == 2 else "Now"
        if k not in files:
            out.append((cap, None, v))
        elif not missing and not bad:
            kind, data = KINDS[files[k].suffix.lower()], None
            if k in still:
                buf = io.BytesIO()
                (still[k].crop(box) if box else still[k]).save(buf, "WEBP", quality=84, method=5)
                kind, data = "webp", buf.getvalue()
            out.append((cap, f"data:image/{kind};base64," + base64.b64encode(data or files[k].read_bytes()).decode(), None))
    return out


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(errors="replace")                                  # a Windows console may lack some letters
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out, e = Path(sys.argv[1]), Path(sys.argv[2]), html.escape
    spec, bad, warn, body, listed = json.loads(src.read_text(encoding="utf-8-sig")), [], [], [], []
    cards = [c for kind in ("change", "question") for c in spec.get("cards", []) if kind in c]
    if not spec.get("title") or not cards or len(cards) != len(spec["cards"]):
        bad.append('the page needs a "title" and "cards", and every card a "change" or a "question"')
    for n, c in enumerate(cards, int(spec.get("first", 1))):
        kind = "change" if "change" in c else "question"
        name, at = c[kind], f'card {n} "{c[kind]}"'
        choices = c.get("choices") or (["Keep", "Take out"] if kind == "change" else ["Yes", "No"])
        say = next((x for x in choices if x.lower() == str(c.get("say", "Keep")).lower()), None)
        if not say:
            bad.append(f'{at}: "say", your recommendation, has to be one of {", ".join(choices)}')
        bad += [f'{at}: "{k}" is missing' for k in ("text", "why") if not c.get(k)]
        shown = pictures(at, c, src.parent, bad, warn)
        if bad:
            continue
        # A change nobody touches counts as kept only when keeping it is also the recommendation.
        on = "Keep" if kind == "change" and say == "Keep" else None
        ask = "".join(f'<label><input type="radio" name="{n}" value="{e(x)}"{" checked" if x == on else ""}>{e(x)}</label>' for x in [*choices, "Other"])
        two = "".join(f"<div>{cap}" + (f'<button class="pic"><img src="{uri}" alt="{cap}"></button>' if uri else f"<pre>{e(text)}</pre>") + "</div>" for cap, uri, text in shown)
        if kind not in listed:
            listed.append(kind)
            body.append(f"<h2>{kind.title()}s</h2>")
        body.append(f'<section id="{n}" data-title="{e(name)}" data-say="{e(say)}"><h3>{n}. {e(name)}</h3><p>{e(c["text"])}</p><p><b>I recommend: {e(say)}.</b> {e(c["why"])}</p>'
                    f'<div class="ask" role="radiogroup" aria-label="{e(name)}">{ask}</div><textarea aria-label="What would you like instead?" placeholder="What would you like instead?"></textarea>'
                    + (f'<div class="two">{two}</div>' if two else "") + "</section>")
        print(f"{n}. {name}: {say}")
    for w in warn:
        print("Look at", w)
    if bad:
        sys.exit("No page written:\n- " + "\n- ".join(bad))
    intro = f'<p>{e(spec["intro"])}</p>' if spec.get("intro") else ""
    out.write_bytes((PAGE % {"title": e(spec["title"]), "body": intro + "".join(body)}).encode("utf-8"))
    print(f"{out}, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
