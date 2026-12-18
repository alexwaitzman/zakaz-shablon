#!/usr/bin/env python3
"""Сборка КП в PDF: python3 build_kp.py data.json out.pdf
data.json: поля как в sample_data.json. Нужен node + playwright (chromium)."""
import json, sys, html, pathlib
import subprocess, os

here = pathlib.Path(__file__).parent
d = json.load(open(sys.argv[1], encoding="utf-8"))
out = pathlib.Path(sys.argv[2]).resolve()
e = lambda s: html.escape(str(s))

def ul(items): return "<ul class='card' style='border:0;padding:0;margin:0;list-style:disc;padding-left:5mm'>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"
rep = {
 "sample_display": "block" if d.get("sample") else "none",
 "client": e(d["client"]), "date": e(d["date"]), "number": e(d["number"]),
 "valid_until": e(d["valid_until"]), "phone": e(d["phone"]),
 "understanding": "".join(f"<p>{e(p)}</p>" for p in d["understanding"]),
 "offer_cards": "".join(
   f"<div class='card'><b>{e(o['title'])}</b><span class='badge'>{e(o['tag'])}</span><ul>" + "".join(f"<li>{e(i)}</li>" for i in o["items"]) + "</ul></div>"
   for o in d["offers"]),
 "timeline": f"<p>{e(d['timeline'])}</p>",
 "price_rows": "".join(f"<tr><td>{e(n)}</td><td class='n'>{e(p)}</td></tr>" for n, p in d["prices"]),
 "total": e(d["total"]), "price_note": e(d["price_note"]), "payment": e(d["payment"]),
 "from_you": ul(d["from_you"]), "not_included": ul(d["not_included"]),
 "next_steps": "".join(f"<li>{e(s)}</li>" for s in d["next_steps"]),
}
t = (here / "kp_template.html").read_text(encoding="utf-8")
for k, v in rep.items(): t = t.replace("{{" + k + "}}", v)
tmp = here / "_kp_tmp.html"; tmp.write_text(t, encoding="utf-8")
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto(process.argv[1],{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:process.argv[2],format:'A4',printBackground:true,preferCSSPageSize:true});await b.close()})()"""
subprocess.run(["node", "-e", js, tmp.as_uri(), str(out)], check=True)
tmp.unlink()
print("ok", out)
