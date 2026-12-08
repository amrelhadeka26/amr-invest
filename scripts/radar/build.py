#!/usr/bin/env python3
"""Weekly Investment Radar: one data file -> Arabic email + EN/AR web pages.

Usage: python3 scripts/radar/build.py scripts/radar/data/2026-12-06.json
Writes: radar/<day>/index.html, ar/radar/<day>/index.html, radar/<day>/email.html (Arabic email for Brevo)
and points /radar/ and /ar/radar/ at the newest week in _redirects.
Email rules: colours as bgcolor + inline background-color (Gmail strips CSS `background:`), bars as nested tables.
"""
import json, re, sys, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = "https://invest.amrelhadeka.com"
INK, WHITE, GREEN, RED, BG, GREY = "#1D1D1F", "#FFFFFF", "#15803D", "#DC2626", "#F6F5F2", "#ECECEC"
FONT = "Rubik,Tahoma,Arial,sans-serif"


def ltr(s):  # numbers and latin runs inside Arabic lines
    return re.sub(r"([0-9][0-9.,%]*|[A-Za-z][A-Za-z0-9-]*)", r'<span dir="ltr">\1</span>', s)


def arrows(s):
    return s.replace("▲", f'<span style="color:{GREEN}">▲</span>').replace("▼", f'<span style="color:{RED}">▼</span>')


def lead(s):
    a, sep, b = s.partition(":")
    return f"<b>{a}:</b>{b}" if sep else s


def cell(color, inner, style=""):
    return f'<td bgcolor="{color}" style="background-color:{color};{style}">{inner}</td>'


def bar(pct, color, track=None, h=10):
    fill = f'<table role="presentation" width="{pct}%" align="{{ALIGN}}" cellpadding="0" cellspacing="0" border="0"><tr>{cell(color, "&nbsp;", f"border-radius:{h//2}px;height:{h}px;font-size:0;line-height:0")}</tr></table>'
    if not track:
        return fill
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>{cell(track, fill, f"border-radius:{h//2}px")}</tr></table>'


def icon(color, ch, size=32):
    return f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="{size}" height="{size}" bgcolor="{color}" align="center" valign="middle" style="background-color:{color};border-radius:9px;color:#FFFFFF;font-weight:800;font-size:15px">{ch}</td></tr></table>'


def radar(d, lang, for_email):
    t = d[lang]
    rtl = lang == "ar"
    al, op = ("right", "left") if rtl else ("left", "right")
    dir_ = "rtl" if rtl else "ltr"
    fx = ltr if rtl else (lambda s: s)
    top = ""
    if for_email:  # Arabic email -> English web version (same EN/عربي switch as the site)
        top = f'<tr><td style="padding:0 4px 8px;text-align:{op};font-size:13px"><a href="{SITE}/radar/{d["day"]}/" style="color:{INK};font-weight:700;text-decoration:underline">Read in English</a> <span style="color:#77777A">· <a href="{SITE}/ar/radar/{d["day"]}/" style="color:#77777A">افتح في المتصفح</a></span></td></tr>'
    pills = f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="{op}"><tr>{cell(WHITE, t["range"], f"border-radius:10px;padding:5px 10px;font-size:12px;font-weight:700;color:{INK};white-space:nowrap")}</tr></table>'
    tile = lambda k: (f'<div style="font-size:22px">{t[k]["emoji"]}</div>'
                      f'<div style="font-size:13px;color:#6B6B6E;padding-top:4px">{fx(t[k]["label"])}</div>'
                      f'<div style="font-size:28px;font-weight:800;line-height:1.2;color:{INK}">{arrows(fx(t[k]["value"]))}</div>'
                      f'<div style="font-size:12px;color:{INK}">{arrows(fx(t[k]["sub"]))}</div>'
                      + (f'<div style="font-size:13px;font-weight:700;color:{GREEN};padding-top:4px">{fx(t[k]["note"])}</div>' if t[k].get("note") else ""))
    tstyle = f"border-radius:16px;padding:14px;text-align:{al};vertical-align:top"
    gap = '<tr><td style="height:{h}px;font-size:0;line-height:0">&nbsp;</td></tr>'
    means = "".join(
        f'<tr><td width="40" valign="top" style="padding-bottom:12px">{icon({"red": RED, "ink": INK, "green": GREEN}[m["c"]], m["i"])}</td>'
        f'<td valign="top" style="padding:{"0 8px 12px 0" if rtl else "0 0 12px 8px"};font-size:15px;line-height:1.55;color:{INK};text-align:{al}"><b>{fx(m["h"])}</b> {fx(m["t"])}</td></tr>'
        for m in t["means"])
    o = t["option"]
    meters = "".join(
        f'<tr><td width="96" style="padding:6px 0;font-size:13px;color:{INK};text-align:{al};white-space:nowrap">{fx(r[0])}</td>'
        f'<td valign="middle">{bar(r[1], GREEN, GREY)}</td><td width="96" style="text-align:{op};font-size:13px;font-weight:700;color:{INK}">{fx(r[2])}</td></tr>'
        for r in o["meters"])
    tp = t["tip"]
    tiprows = "".join(
        f'<tr><td width="96" style="padding:6px 0;font-size:13px;color:#FFFFFF;text-align:{al};white-space:nowrap">{fx(r[0])}</td>'
        f'<td valign="middle">{bar(r[1], r[3], None, 12)}</td><td width="96" style="text-align:{op};font-size:13px;font-weight:700;color:#FFFFFF">{fx(r[2])}</td></tr>'
        for r in tp["rows"])
    pre = "/ar" if rtl else ""
    srcs = " · ".join(f'<a href="{html.escape(s[1])}" style="color:#8E8E91">{s[0]}</a>' for s in t["sources"])
    out = f'''<table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px;width:100%;margin:0 auto">
{top}
<tr>{cell(INK, f"""
  <table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td style="text-align:{al};vertical-align:top"><div style="font-size:24px;font-weight:800;color:#FFFFFF">الاستثمار ببساطة</div><div style="font-size:14px;color:#C9C9CB;padding-top:2px">{t["kicker"]}</div></td>
    <td style="text-align:{op};vertical-align:top">{pills}</td></tr></table>
  <div style="font-size:24px;font-weight:800;line-height:1.4;color:#FFFFFF;padding-top:18px">{fx(t["h1"])}</div>
  <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="{al}" style="margin-top:6px"><tr>{cell(WHITE, fx(t["h2"]), f"border-radius:10px;padding:2px 10px 5px;font-size:24px;font-weight:800;line-height:1.4;color:{INK}")}</tr></table>
""", f"border-radius:20px;padding:22px 20px;text-align:{al}")}</tr>
{gap.format(h=14)}
<tr><td style="font-size:14px;font-weight:700;color:#77777A;padding:0 4px 8px;text-align:{al}">{t["numbers"]}</td></tr>
<tr><td><table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0">
  <tr>{cell(WHITE, tile("tbills"), tstyle).replace("<td ", '<td width="49%" ', 1)}<td width="2%" style="font-size:0">&nbsp;</td>{cell(WHITE, tile("gold"), tstyle).replace("<td ", '<td width="49%" ', 1)}</tr>
  <tr><td colspan="3" style="height:10px;font-size:0;line-height:0">&nbsp;</td></tr>
  <tr>{cell(WHITE, tile("egx"), tstyle)}<td style="font-size:0">&nbsp;</td>{cell(WHITE, tile("usd"), tstyle)}</tr>
</table></td></tr>
{gap.format(h=10)}
<tr>{cell(WHITE, f"""<table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td width="40" valign="middle">{icon(RED, "%", 34)}</td>
  <td valign="middle" style="font-size:15px;line-height:1.5;color:{INK};text-align:{al};padding-{al}:8px">{lead(fx(t["inflation"]))}</td></tr></table>""", "border-radius:16px;padding:12px 14px")}</tr>
{gap.format(h=16)}
<tr>{cell(WHITE, f"""<div style="font-size:14px;font-weight:700;color:#77777A;padding-bottom:10px">{t["means_h"]}</div>
  <table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0">{means}</table>""", f"border-radius:16px;padding:16px 14px 4px;text-align:{al}")}</tr>
{gap.format(h=16)}
<tr>{cell(WHITE, f"""<div style="font-size:14px;font-weight:700;color:#77777A">{o["kicker"]}</div>
  <div style="font-size:22px;font-weight:800;color:{INK};padding-top:6px">{o["name"]} <span style="font-weight:500;color:#77777A;font-size:16px">{o["alt"]}</span></div>
  <div style="font-size:15px;line-height:1.6;color:{INK};padding-top:2px">{fx(o["what"])}</div>
  <table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px">{meters}</table>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px"><tr>{cell(BG, "⚠️ " + fx(o["warn"]), f"border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.6;color:{INK};text-align:{al}")}</tr></table>
  <div style="font-size:14px;line-height:1.6;color:{INK};padding-top:10px"><b>{o["how_h"]}</b> {fx(o["how"])}</div>""", f"border-radius:16px;padding:16px 14px;text-align:{al}")}</tr>
{gap.format(h=16)}
<tr>{cell(INK, f"""<div style="font-size:14px;font-weight:700;color:#C9C9CB">{tp["kicker"]}</div>
  <div style="font-size:22px;font-weight:800;color:#FFFFFF;padding-top:6px">{tp["h"]}</div>
  <div style="font-size:15px;line-height:1.6;color:#E4E4E6;padding-top:6px">{tp["t"]}</div>
  <table role="presentation" dir="{dir_}" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px">{tiprows}</table>
  <div style="font-size:12px;line-height:1.6;color:#C9C9CB;padding-top:10px">{lead(fx(tp["note"]))}</div>
  <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="{al}" style="margin-top:14px"><tr>
    {cell(WHITE, f'<a href="{SITE}{pre}/calculator/" style="color:{INK};text-decoration:none;font-weight:700;font-size:15px">{tp["b1"]}</a>', "border-radius:12px;padding:11px 16px")}
    <td width="8" style="font-size:0">&nbsp;</td>
    <td style="border:2px solid #FFFFFF;border-radius:12px;padding:9px 16px"><a href="{SITE}{pre}/learn/" style="color:#FFFFFF;text-decoration:none;font-weight:700;font-size:15px">{tp["b2"]}</a></td>
  </tr></table>""", f"border-radius:16px;padding:18px 16px;text-align:{al}")}</tr>
<tr><td style="padding:18px 8px 6px;text-align:center">
  <div style="font-size:15px;font-weight:700;color:{INK}">الاستثمار ببساطة.. دي مش توصية.. دي دردشة</div>
  <div style="font-size:12px;color:#77777A;line-height:1.7;padding-top:6px">{t["disclaimer"]} · <a href="{SITE}{pre}/" style="color:#77777A">invest.amrelhadeka.com</a></div>
  <div style="font-size:11px;color:#8E8E91;line-height:1.8;padding-top:6px">{t["sources_h"]} {srcs}</div>
</td></tr>
</table>'''
    return out.replace("{ALIGN}", al)


def email(d):
    body = radar(d, "ar", True)
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"></head>
<body dir="rtl" bgcolor="{BG}" style="margin:0;padding:0;background-color:{BG};font-family:{FONT};color:{INK}">
<table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{BG}" style="background-color:{BG}"><tr><td align="center" style="padding:16px 8px">
{body}
</td></tr></table></body></html>'''


def page(d, lang):
    """Wrap the radar in the site's own header, footer and EN/عربي toggle (taken from a lesson page)."""
    t = d[lang]
    day = d["day"]
    src = ROOT / ("ar/learn/first-steps/index.html" if lang == "ar" else "learn/first-steps/index.html")
    s = src.read_text()
    head, rest = s.split('<main id="main" class="article">', 1)
    _, tail = rest.split("</main>", 1)
    en_url, ar_url = f"/radar/{day}/", f"/ar/radar/{day}/"
    url = ar_url if lang == "ar" else en_url
    head = head.replace("/ar/learn/first-steps/", ar_url).replace("/learn/first-steps/", en_url)
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(t['title'])}</title>", head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + html.escape(t["desc"]), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r"\g<1>" + html.escape(t["title"]), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + html.escape(t["desc"]), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", head, flags=re.S)
    head = head.replace("</style>", ".radar-wrap{padding:24px 16px 64px;background:#F6F5F2}.radar-wrap a{text-decoration:none}\n</style>", 1)
    tail = re.sub(r"track\('view','[^']*',1\)", f"track('view','{'ar-' if lang == 'ar' else ''}radar-{day}',1)", tail)
    main = f'<main id="main" class="radar-wrap" style="font-family:{FONT}">\n{radar(d, lang, False)}\n</main>'
    return head + main + tail


def main():
    d = json.loads(pathlib.Path(sys.argv[1]).read_text())
    day = d["day"]
    for lang, path in (("en", f"radar/{day}/index.html"), ("ar", f"ar/radar/{day}/index.html")):
        p = ROOT / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page(d, lang))
    # email copy served at /radar/<day>/email.html so Brevo can load it by URL (htmlUrl)
    (ROOT / f"radar/{day}/email.html").write_text(email(d))
    red = ROOT / "_redirects"
    lines = [l for l in red.read_text().splitlines() if not re.match(r"^/(ar/)?radar/? ", l)]
    lines += [f"/radar /radar/{day}/ 302", f"/radar/ /radar/{day}/ 302", f"/ar/radar /ar/radar/{day}/ 302", f"/ar/radar/ /ar/radar/{day}/ 302"]
    red.write_text("\n".join(lines) + "\n")
    print("built", day)


if __name__ == "__main__":
    main()
