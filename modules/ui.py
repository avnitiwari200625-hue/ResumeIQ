"""Presentation layer: CSS and small HTML component builders for the Streamlit app.

Every function returns an HTML string. Rules that keep it safe and working:
* every piece of text goes through esc(), because resume text is untrusted;
* output is "compacted" to one line, because Streamlit's markdown treats
  indented or blank-line-separated HTML as code;
* only numbers computed here end up inside style="..." attributes.
"""
import html

PALETTE = ["#0F766E", "#0B1F3A", "#14B8A6", "#64748B", "#F59E0B", "#38BDF8", "#94A3B8"]


def esc(value) -> str:
    """HTML-escape untrusted text. '$' is escaped too so Streamlit does not read it as LaTeX."""
    return html.escape("" if value is None else str(value)).replace("$", "&#36;")


def compact(markup: str) -> str:
    return "".join(line.strip() for line in markup.splitlines())


def _num(value, low=0.0, high=100.0) -> float:
    try:
        return max(low, min(high, float(value)))
    except (TypeError, ValueError):
        return low


def rating_color(score: float) -> str:
    if score >= 85: return "#16A34A"
    if score >= 70: return "#0F766E"
    if score >= 50: return "#D97706"
    return "#DC2626"


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{--navy:#0B1F3A;--ink:#1F2937;--muted:#6B7280;--accent:#0F766E;--accent2:#14B8A6;--soft:#E6F4F1;--line:#E5E7EB;--bg:#F6F8FB;}
html,body,.stApp,[class*="css"]{font-family:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;}
.stApp{background:var(--bg);}
.block-container{padding-top:1.6rem;padding-bottom:3rem;max-width:1180px;}
#MainMenu,footer,[data-testid="stAppDeployButton"]{visibility:hidden;display:none;}
h1,h2,h3,h4{color:var(--navy);letter-spacing:-0.02em;font-weight:700;}
.stButton>button,.stDownloadButton>button,.stLinkButton>a,[data-testid="stPageLink"] a{border-radius:10px;font-weight:600;border:1px solid var(--line);transition:all .15s ease;}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"],.stDownloadButton>button[kind="primary"]{background:linear-gradient(135deg,#0F766E,#0B5F58);border:none;color:#fff;box-shadow:0 4px 12px rgba(15,118,110,.28);}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-1px);box-shadow:0 6px 16px rgba(11,31,58,.12);}
[data-testid="stFileUploaderDropzone"]{border:2px dashed #8FD0C9;background:#F3FBF9;border-radius:14px;}
.stTabs [data-baseweb="tab-list"]{gap:6px;border-bottom:1px solid var(--line);}
.stTabs [data-baseweb="tab"]{font-weight:600;padding:10px 16px;}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px;}
[data-testid="stExpander"]{border-radius:12px;background:#fff;}
.riq-hero{position:relative;overflow:hidden;background:linear-gradient(135deg,#0B1F3A 0%,#0F4C5C 55%,#0F766E 100%);color:#fff;border-radius:22px;padding:46px 50px;box-shadow:0 14px 34px rgba(11,31,58,.20);margin-bottom:22px;}
.riq-hero:after{content:"";position:absolute;right:-70px;top:-70px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(45,212,191,.35),rgba(45,212,191,0) 70%);}
.riq-hero-title{max-width:720px;font-size:2.5rem;font-weight:800;line-height:1.15;letter-spacing:-0.03em;margin:12px 0 12px;color:#fff;}
.riq-hero-sub{color:#CFE7E4;font-size:1.05rem;line-height:1.65;max-width:620px;}
.riq-eyebrow{display:inline-block;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);padding:5px 13px;border-radius:999px;font-size:.74rem;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:#fff;}
.riq-banner{background:linear-gradient(135deg,#0B1F3A,#0F4C5C);border-radius:18px;padding:26px 32px;margin-bottom:20px;box-shadow:0 8px 22px rgba(11,31,58,.14);}
.riq-banner-title{font-size:1.65rem;font-weight:800;color:#fff;letter-spacing:-0.02em;}
.riq-banner-sub{color:#B9D9D5;font-size:.95rem;margin-top:4px;}
.riq-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px 24px;box-shadow:0 1px 2px rgba(16,24,40,.04),0 6px 16px rgba(16,24,40,.04);box-sizing:border-box;}
.riq-card-title{font-weight:700;color:var(--navy);font-size:1.03rem;}
.riq-card-sub{color:var(--muted);font-size:.84rem;margin:2px 0 14px;}
.riq-grid{display:grid;gap:16px;margin-bottom:18px;}
.riq-g2{grid-template-columns:repeat(2,minmax(0,1fr));}
.riq-g3{grid-template-columns:repeat(3,minmax(0,1fr));}
.riq-g4{grid-template-columns:repeat(4,minmax(0,1fr));}
@media(max-width:900px){.riq-g3,.riq-g4{grid-template-columns:repeat(2,minmax(0,1fr));}.riq-hero{padding:30px 24px;}.riq-hero-title{font-size:1.9rem;}}
@media(max-width:560px){.riq-g2,.riq-g3,.riq-g4{grid-template-columns:1fr;}}
.riq-stat{background:#fff;border:1px solid var(--line);border-top:3px solid var(--accent);border-radius:14px;padding:16px 18px;box-shadow:0 1px 2px rgba(16,24,40,.04);}
.riq-stat.t-navy{border-top-color:#0B1F3A;}.riq-stat.t-amber{border-top-color:#D97706;}.riq-stat.t-blue{border-top-color:#38BDF8;}
.riq-stat-label{font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);}
.riq-stat-value{font-size:1.9rem;font-weight:800;color:var(--navy);margin-top:4px;letter-spacing:-0.02em;}
.riq-stat-hint{font-size:.8rem;color:var(--muted);margin-top:2px;}
.riq-chip{display:inline-block;padding:5px 13px;margin:3px 6px 3px 0;border-radius:999px;font-size:.82rem;font-weight:500;border:1px solid;}
.riq-chip-ok{background:#E6F4F1;color:#0B5F58;border-color:#BFE3DE;}
.riq-chip-miss{background:#fff;color:#6B7280;border-color:#CBD5E1;border-style:dashed;}
.riq-chip-bad{background:#FEF2F2;color:#B91C1C;border-color:#FECACA;}
.riq-chip-neutral{background:#F1F5F9;color:#334155;border-color:#E2E8F0;}
.riq-group-title{font-size:.74rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:12px 0 4px;}
.riq-ring-wrap{display:flex;align-items:center;gap:24px;}
.riq-ring{width:150px;height:150px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;}
.riq-ring-in{width:112px;height:112px;border-radius:50%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;}
.riq-ring-val{font-size:2rem;font-weight:800;color:var(--navy);line-height:1;}
.riq-ring-max{font-size:.78rem;color:var(--muted);margin-top:2px;}
.riq-rating{display:inline-block;padding:4px 12px;border-radius:999px;font-weight:700;font-size:.8rem;color:#fff;}
.riq-muted{color:var(--muted);font-size:.85rem;line-height:1.55;}
.riq-prog{margin:10px 0 14px;}
.riq-prog-head{display:flex;justify-content:space-between;font-size:.86rem;font-weight:600;color:var(--ink);margin-bottom:6px;}
.riq-track{height:9px;background:#EEF2F6;border-radius:999px;overflow:hidden;}
.riq-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#14B8A6,#0F766E);}
.riq-bar-row{display:grid;grid-template-columns:minmax(90px,170px) 1fr 52px;gap:12px;align-items:center;margin:9px 0;font-size:.84rem;color:var(--ink);}
.riq-bar-val{text-align:right;font-weight:600;color:var(--navy);}
.riq-donut-wrap{display:flex;align-items:center;gap:26px;flex-wrap:wrap;}
.riq-donut{width:150px;height:150px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;}
.riq-donut-in{width:92px;height:92px;border-radius:50%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;}
.riq-legend-row{display:flex;align-items:center;gap:8px;font-size:.84rem;margin:5px 0;color:var(--ink);}
.riq-dot{width:10px;height:10px;border-radius:3px;flex:none;}
.riq-step{display:flex;gap:14px;align-items:flex-start;margin:12px 0;}
.riq-num{width:30px;height:30px;border-radius:9px;background:var(--soft);color:var(--accent);font-weight:800;display:flex;align-items:center;justify-content:center;flex:none;}
.riq-step-title{font-weight:700;color:var(--navy);font-size:.95rem;}
.riq-tag{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,#E6F4F1,#CFEDE8);color:var(--accent);font-weight:800;font-size:.8rem;display:flex;align-items:center;justify-content:center;margin-bottom:12px;}
.riq-crit{padding:14px 0;border-bottom:1px solid #EEF2F6;}
.riq-crit:last-child{border-bottom:none;}
.riq-crit-head{display:flex;justify-content:space-between;font-weight:600;color:var(--navy);font-size:.93rem;margin-bottom:7px;}
.riq-tip{display:flex;gap:12px;background:#F8FAFC;border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:8px 0;font-size:.9rem;color:var(--ink);line-height:1.5;}
.riq-kv{display:grid;grid-template-columns:110px 1fr;gap:6px 12px;font-size:.88rem;}
.riq-kv-k{color:var(--muted);font-weight:600;}
.riq-kv-v{color:var(--ink);word-break:break-word;}
.riq-empty{text-align:center;background:#fff;border:1px dashed #CBD5E1;border-radius:16px;padding:40px 24px;}
.riq-empty-title{font-weight:700;color:var(--navy);font-size:1.05rem;}
.riq-brand{background:linear-gradient(160deg,#0B1F3A,#0F4C5C 60%,#0F766E);border-radius:22px;padding:42px 38px;color:#fff;min-height:430px;box-shadow:0 14px 34px rgba(11,31,58,.20);}
.riq-logo{display:flex;align-items:center;gap:10px;font-weight:800;font-size:1.25rem;letter-spacing:-0.02em;}
.riq-logo-mark{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,#2DD4BF,#0F766E);display:flex;align-items:center;justify-content:center;font-weight:800;color:#fff;}
.riq-brand li{margin:12px 0;color:#CFE7E4;line-height:1.5;}
.riq-user{display:flex;align-items:center;gap:10px;padding:12px;border-radius:12px;background:rgba(255,255,255,.07);margin:6px 0 10px;}
.riq-avatar{width:38px;height:38px;border-radius:50%;background:#14B8A6;color:#06302C;font-weight:800;display:flex;align-items:center;justify-content:center;object-fit:cover;flex:none;}
.riq-user-name{font-weight:700;font-size:.9rem;color:#fff;}
.riq-user-mail{font-size:.75rem;color:#9FB8C8;word-break:break-all;}
.riq-live{display:inline-flex;align-items:center;gap:6px;font-size:.78rem;font-weight:700;color:#0B5F58;background:#E6F4F1;border-radius:999px;padding:4px 11px;}
"""


def css() -> str:
    """The stylesheet (injected inside a <style> tag, so newlines are fine here)."""
    return CSS


# ----------------------------------------------------------------------------- blocks
def hero(eyebrow, title, subtitle) -> str:
    return compact(f"""<div class="riq-hero"><span class="riq-eyebrow">{esc(eyebrow)}</span>
<div class="riq-hero-title">{esc(title)}</div><div class="riq-hero-sub">{esc(subtitle)}</div></div>""")


def banner(title, subtitle="") -> str:
    sub = f'<div class="riq-banner-sub">{esc(subtitle)}</div>' if subtitle else ""
    return compact(f'<div class="riq-banner"><div class="riq-banner-title">{esc(title)}</div>{sub}</div>')


def card(title, body_html, subtitle="") -> str:
    """body_html must already be safe (built by this module)."""
    sub = f'<div class="riq-card-sub">{esc(subtitle)}</div>' if subtitle else '<div style="height:12px"></div>'
    return compact(f'<div class="riq-card"><div class="riq-card-title">{esc(title)}</div>{sub}{body_html}</div>')


def grid(cells, cols=3) -> str:
    return compact(f'<div class="riq-grid riq-g{int(cols)}">' + "".join(cells) + "</div>")


def stat_card(label, value, hint="", tone="") -> str:
    tone_class = f" t-{esc(tone)}" if tone in ("navy", "amber", "blue") else ""
    hint_html = f'<div class="riq-stat-hint">{esc(hint)}</div>' if hint else ""
    return compact(f'<div class="riq-stat{tone_class}"><div class="riq-stat-label">{esc(label)}</div>'
                   f'<div class="riq-stat-value">{esc(value)}</div>{hint_html}</div>')


def chips(items, tone="ok", empty="None") -> str:
    cls = {"ok": "riq-chip-ok", "miss": "riq-chip-miss", "bad": "riq-chip-bad"}.get(tone, "riq-chip-neutral")
    if not items:
        return f'<span class="riq-muted">{esc(empty)}</span>'
    return "".join(f'<span class="riq-chip {cls}">{esc(i)}</span>' for i in items)


def chip_groups(groups: dict, tone="ok") -> str:
    parts = []
    for name, items in groups.items():
        if items:
            parts.append(f'<div class="riq-group-title">{esc(name)}</div>{chips(items, tone)}')
    return compact("".join(parts)) if parts else '<span class="riq-muted">Nothing detected</span>'


def score_ring(score, rating, maximum=100) -> str:
    pct = _num(100 * _num(score, 0, maximum) / maximum)
    deg = pct * 3.6
    color = rating_color(_num(score))
    return compact(f"""<div class="riq-ring-wrap"><div class="riq-ring" style="background:conic-gradient({color} 0deg {deg:.1f}deg,#E5E7EB {deg:.1f}deg 360deg)">
<div class="riq-ring-in"><div class="riq-ring-val">{esc(score)}</div><div class="riq-ring-max">/ {esc(maximum)}</div></div></div>
<div><span class="riq-rating" style="background:{color}">{esc(rating)}</span></div></div>""")


def progress(label, pct, display=None) -> str:
    p = _num(pct)
    shown = display if display is not None else f"{p:.0f}%"
    return compact(f'<div class="riq-prog"><div class="riq-prog-head"><span>{esc(label)}</span><span>{esc(shown)}</span></div>'
                   f'<div class="riq-track"><div class="riq-fill" style="width:{p:.1f}%"></div></div></div>')


def bar_list(rows, suffix="", maximum=None) -> str:
    """rows: [(label, value)]. Bars are scaled to the largest value unless maximum is given."""
    rows = [(l, v) for l, v in rows]
    if not rows:
        return '<span class="riq-muted">No data</span>'
    top = maximum or max((_num(v, 0, float("inf")) for _, v in rows), default=1) or 1
    out = []
    for label, value in rows:
        width = _num(100 * _num(value, 0, float("inf")) / top)
        out.append(f'<div class="riq-bar-row"><div>{esc(label)}</div><div class="riq-track"><div class="riq-fill" '
                   f'style="width:{width:.1f}%"></div></div><div class="riq-bar-val">{esc(value)}{esc(suffix)}</div></div>')
    return compact("".join(out))


def donut(items: dict, centre_label="skills") -> str:
    data = [(k, _num(v, 0, float("inf"))) for k, v in items.items() if _num(v, 0, float("inf")) > 0]
    total = sum(v for _, v in data)
    if not total:
        return '<span class="riq-muted">Nothing to show yet</span>'
    stops, start, legend = [], 0.0, []
    for i, (name, value) in enumerate(data):
        color = PALETTE[i % len(PALETTE)]
        end = start + 360 * value / total
        stops.append(f"{color} {start:.1f}deg {end:.1f}deg")
        legend.append(f'<div class="riq-legend-row"><span class="riq-dot" style="background:{color}"></span>'
                      f'{esc(name)} <b>{esc(int(value) if float(value).is_integer() else value)}</b></div>')
        start = end
    return compact(f"""<div class="riq-donut-wrap"><div class="riq-donut" style="background:conic-gradient({",".join(stops)})">
<div class="riq-donut-in"><div class="riq-ring-val" style="font-size:1.5rem">{esc(int(total))}</div>
<div class="riq-ring-max">{esc(centre_label)}</div></div></div><div>{"".join(legend)}</div></div>""")


def steps(items) -> str:
    return compact("".join(
        f'<div class="riq-step"><div class="riq-num">{i}</div><div><div class="riq-step-title">{esc(t)}</div>'
        f'<div class="riq-muted">{esc(d)}</div></div></div>' for i, (t, d) in enumerate(items, 1)))


def feature_cards(items) -> str:
    return grid([card_plain(tag, title, text) for tag, title, text in items], cols=3)


def card_plain(tag, title, text) -> str:
    return compact(f'<div class="riq-card"><div class="riq-tag">{esc(tag)}</div><div class="riq-card-title">{esc(title)}</div>'
                   f'<div class="riq-muted" style="margin-top:6px">{esc(text)}</div></div>')


def criterion_row(name, points, maximum, explanation) -> str:
    pct = 100 * _num(points, 0, maximum) / maximum if maximum else 0
    return compact(f'<div class="riq-crit"><div class="riq-crit-head"><span>{esc(name)}</span><span>{esc(points)} / {esc(maximum)}</span></div>'
                   f'<div class="riq-track"><div class="riq-fill" style="width:{pct:.1f}%"></div></div>'
                   f'<div class="riq-muted" style="margin-top:7px">{esc(explanation)}</div></div>')


def numbered_tips(items) -> str:
    return compact("".join(f'<div class="riq-tip"><div class="riq-num">{i}</div><div>{esc(t)}</div></div>'
                           for i, t in enumerate(items, 1)))


def kv_table(rows) -> str:
    cells = []
    for key, value in rows:
        shown = esc(value) if value else '<span class="riq-muted">Not found</span>'
        cells.append(f'<div class="riq-kv-k">{esc(key)}</div><div class="riq-kv-v">{shown}</div>')
    return compact('<div class="riq-kv">' + "".join(cells) + "</div>")


def empty_state(title, text) -> str:
    return compact(f'<div class="riq-empty"><div class="riq-empty-title">{esc(title)}</div>'
                   f'<div class="riq-muted" style="margin-top:6px">{esc(text)}</div></div>')


def logo() -> str:
    return '<div class="riq-logo"><div class="riq-logo-mark">R</div><span>ResumeIQ</span></div>'


def login_brand_panel() -> str:
    return compact(f"""<div class="riq-brand">{logo()}
<div class="riq-hero-title" style="font-size:1.9rem;margin-top:34px">Know exactly how your resume reads.</div>
<ul style="padding-left:18px;margin-top:18px"><li>Skill detection across six categories</li><li>Coverage for your target career field</li>
<li>A transparent, rule-based quality score</li><li>Anonymised analytics for Power BI</li></ul></div>""")


def safe_image_url(url):
    """Only plain https image URLs are allowed (profile pictures)."""
    if isinstance(url, str) and url.startswith("https://") and not any(c in url for c in "\"'<>\n "):
        return url
    return None


def user_card(name, email="", picture=None) -> str:
    initial = esc((name or "?")[:1].upper())
    pic = safe_image_url(picture)
    avatar = (f'<img class="riq-avatar" src="{esc(pic)}" referrerpolicy="no-referrer" alt="">' if pic
              else f'<div class="riq-avatar">{initial}</div>')
    mail = f'<div class="riq-user-mail">{esc(email)}</div>' if email else ""
    return compact(f'<div class="riq-user">{avatar}<div><div class="riq-user-name">{esc(name)}</div>{mail}</div></div>')
