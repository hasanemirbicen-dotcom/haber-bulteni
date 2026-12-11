#!/usr/bin/env python3
"""Günlük Bültenim site generator.

Kullanım: python3 build.py <gunluk.json>
gunluk.json: {"news": {...}, "istanbul": {...}}  (o günün haber ve etkinlik verisi)
Kalıcı veriler: data/programs.json, data/events.json
Çıktı: index.html, archive/YYYY-MM-DD.html, archive/index.html
"""
import json, os, sys, html, glob
from datetime import datetime, date
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.abspath(__file__))
TZ = ZoneInfo("Europe/Istanbul")
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def e(s):
    return html.escape(str(s or ""), quote=True)


def tr_date(d, weekday=True):
    s = f"{d.day} {AYLAR[d.month - 1]} {d.year}"
    return s + (f" {GUNLER[d.weekday()]}" if weekday else "")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


CSS = """
:root{--bg:#faf8f3;--card:#fff;--ink:#1d1d1f;--muted:#6b6b70;--line:#e4e0d6;--accent:#b3261e;
--accent-soft:#fdecea;--link:#0b57d0;--alert-bg:#fff4d6;--alert-line:#e0a100;--chip:#efece4;--closed:#9a9a9a}
@media (prefers-color-scheme:dark){:root{--bg:#121214;--card:#1c1c1f;--ink:#ececee;--muted:#a0a0a8;
--line:#2e2e33;--accent:#ff6b5e;--accent-soft:#3a1d1b;--link:#8ab4f8;--alert-bg:#2b2410;--alert-line:#d4a017;
--chip:#2a2a2e;--closed:#6c6c72}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Georgia,'Times New Roman',serif}
a{color:var(--link)}
.wrap{max-width:1040px;margin:0 auto;padding:0 16px 48px}
header{text-align:center;border-bottom:3px double var(--ink);padding:28px 0 14px;margin-bottom:24px}
header h1{font-size:clamp(2rem,6vw,3.2rem);margin:0;letter-spacing:.02em}
header .meta{font-family:system-ui,sans-serif;color:var(--muted);font-size:.9rem;margin-top:6px}
h2{font-size:1.5rem;border-bottom:1px solid var(--line);padding-bottom:6px;margin:36px 0 16px}
.sans{font-family:system-ui,-apple-system,'Segoe UI',sans-serif}
.alert{background:var(--alert-bg);border:2px solid var(--alert-line);border-left-width:8px;border-radius:10px;padding:16px 18px}
.alert h2{margin-top:0;border:0;color:var(--ink)}
.alert ul{list-style:none;padding:0;margin:0;display:grid;gap:12px}
.alert li{background:var(--card);border-radius:8px;padding:12px 14px;border:1px solid var(--line)}
.alert .when{font-weight:700;color:var(--accent);font-family:system-ui,sans-serif;font-size:.9rem}
.alert .title{font-weight:700;font-size:1.08rem}
.alert .why{font-size:.95rem}
.mailbtn{display:inline-block;margin-top:8px;padding:8px 12px;border-radius:6px;background:var(--link);color:var(--bg)!important;text-decoration:none;font:700 .85rem system-ui,sans-serif}
.mailtxt{white-space:pre-wrap;font-size:.8rem;background:var(--chip);padding:8px;border-radius:6px}
.alert h3.grp{margin:14px 0 8px;font-family:system-ui,sans-serif}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card h3{margin:4px 0 6px;font-size:1.08rem;line-height:1.35}
.card p{margin:0 0 8px}
.tag{display:inline-block;font:600 .72rem/1 system-ui,sans-serif;text-transform:uppercase;letter-spacing:.06em;
background:var(--chip);color:var(--muted);padding:4px 7px;border-radius:4px}
.src{font:.85rem system-ui,sans-serif;color:var(--muted)}
.kur{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:14px;font-family:system-ui,sans-serif}
.kur div{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 14px}
.kur b{font-size:1.2rem}
.info{font:.88rem system-ui,sans-serif;color:var(--muted)}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.filters button{font:600 .9rem system-ui,sans-serif;border:1px solid var(--line);background:var(--card);color:var(--ink);
padding:6px 14px;border-radius:999px;cursor:pointer}
.filters button.on{background:var(--ink);color:var(--bg)}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:var(--card)}
table{border-collapse:collapse;width:100%;font:.86rem/1.45 system-ui,sans-serif;min-width:980px}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--chip);position:sticky;top:0}
tr.closed td{color:var(--closed)}
.badge{display:inline-block;font:700 .7rem/1 system-ui,sans-serif;padding:4px 6px;border-radius:4px;margin-top:4px}
.badge.soon{background:var(--accent);color:#fff}
.badge.closed{background:var(--chip);color:var(--closed)}
footer{margin-top:40px;text-align:center;font:.9rem system-ui,sans-serif;color:var(--muted)}
.staj .card{border-left:5px solid var(--alert-line)}
.staj .card.wait{border-left-color:var(--line);opacity:.85}
.staj .row{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:4px}
.badge.new{background:#1e8e3e;color:#fff}.badge.wait{background:var(--chip);color:var(--muted)}
.badge.open{background:var(--link);color:var(--bg)}
ul.arch{list-style:none;padding:0}ul.arch li{padding:8px 0;border-bottom:1px solid var(--line)}
"""

JS = """
document.querySelectorAll('.filters button').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('.filters button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');
var f=b.dataset.f;document.querySelectorAll('#prog tbody tr').forEach(function(r){
r.style.display=(f==='all'||r.dataset.ulke===f||r.dataset.kat===f)?'':'none';});});});
"""


def page(title, body):
    return f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{e(title)}</title><style>{CSS}</style></head>
<body><div class="wrap">{body}</div></body></html>
"""


def render_internships(today):
    data = load(os.path.join(ROOT, "data/internships.json"), {"internships": []})
    iso = today.isoformat()
    items = [x for x in data.get("internships", [])
             if x.get("durum") != "Kapandı" and not (x.get("son_tarih") and x["son_tarih"] < iso)]

    def key(x):
        acik = x.get("durum") == "Açık"
        return (0 if acik else 1, x.get("son_tarih") or "9999", 0 if x.get("uygunluk") == "Yüksek" else 1)
    items.sort(key=key)

    son = data.get("son_tarama")
    meta = f"Son tarama: {e(tr_date(date.fromisoformat(son)))} · " if son else ""
    out = ["""<section class="staj"><h2>🏗️ Staj İlanları – İnşaat Mühendisliği</h2>
<p class="info">""" + meta + """LinkedIn, Kariyer.net, Youthall ve şirket sayfalarından iki CV'ne (Construction Management /
Construction Materials) göre 3 günde bir seçilir. Başvurmadan önce ilanın hâlâ açık olduğunu kaynaktan teyit et.</p>"""]
    if not items:
        out.append("<p>Şu an listede uygun açık staj ilanı yok.</p></section>")
        return "\n".join(out)
    out.append('<div class="grid">')
    for x in items:
        acik = x.get("durum") == "Açık"
        badges = []
        if x.get("eklendi") and (today - date.fromisoformat(x["eklendi"])).days <= 3:
            badges.append('<span class="badge new">YENİ</span>')
        if x.get("son_tarih"):
            kalan = (date.fromisoformat(x["son_tarih"]) - today).days
            d = tr_date(date.fromisoformat(x["son_tarih"]), False)
            cls = "soon" if kalan <= 14 else "open"
            badges.append(f'<span class="badge {cls}">Son başvuru: {e(d)} · {kalan} gün</span>')
        elif acik:
            badges.append('<span class="badge open">Açık · son tarih belirtilmemiş</span>')
        if not acik:
            badges.append(f'<span class="badge wait">{e(x.get("durum"))}</span>')
        bits = [b for b in (x.get("sehir"), x.get("tur")) if b]
        out.append(f"""<article class="card{'' if acik else ' wait'}"><div class="row"><span class="tag">{e(x.get('cv'))}</span>
<span class="tag">Uygunluk: {e(x.get('uygunluk'))}</span></div>
<h3>{e(x.get('baslik'))}</h3><div class="src"><b>{e(x.get('sirket'))}</b> · {' · '.join(e(b) for b in bits)}</div>
<div class="row" style="margin-top:6px">{''.join(badges)}</div>
<p><b>Neden sana uygun:</b> {e(x.get('neden'))}</p>
<p class="src"><b>Aranan:</b> {e(x.get('gereksinimler'))}</p>
<div class="src">Kaynak: <a href="{e(x.get('url'))}" target="_blank" rel="noopener">{e(x.get('kaynak'))} →</a></div></article>""")
    out.append("</div></section>")
    return "\n".join(out)



def render_professors():
    """Kuzey Amerika (ABD/Kanada) RA/TA hocaları – data/professors.json"""
    from urllib.parse import quote
    profs = load(os.path.join(ROOT, "data/professors.json"), {"professors": []}).get("professors", [])
    if not profs:
        return ""
    def mail(p):
        konu = f"Prospective graduate student (Fall 2027) - {p.get('konu_baslik_en') or 'research assistantship inquiry'}"
        govde = (f"Dear {p.get('hitap') or p.get('ad')},\n\n"
                 "My name is Hasan Emir Biçen, and I am a final-year student at Istanbul Technical University (ITU), "
                 "completing a double major in Civil Engineering and Geomatics Engineering (expected graduation: June 2027). "
                 "My undergraduate thesis investigates LC3 (limestone calcined clay cement) as a low-carbon binder, and my "
                 "geomatics coursework has given me hands-on experience with GNSS, photogrammetry, LiDAR, remote sensing and GIS.\n\n"
                 f"I have been reading about {p.get('ozel_konu_en') or 'your research'}, and I am very interested in contributing to this line of work. "
                 "I am planning to apply for graduate studies starting in Fall 2027, and I would like to ask whether you expect to "
                 "have openings for a funded graduate student (research or teaching assistantship) in your group.\n\n"
                 "I have attached my CV and transcript for your consideration. I would be grateful for the opportunity to discuss "
                 "possible projects at your convenience.\n\n"
                 "Thank you for your time.\n\nBest regards,\nHasan Emir Biçen\n"
                 "Civil Engineering & Geomatics Engineering, Istanbul Technical University")
        return konu, govde
    out = ['<section><h2>🇺🇸🇨🇦 Kuzey Amerika – RA/TA Olarak Çalışabileceğin Hocalar</h2>',
           '<p class="info">ABD ve Kanada\'da transkriptine (İnşaat + Geomatik, LC3 tezi) uygun, burslu yüksek lisans/doktora öğrencisi '
           '(araştırma/öğretim asistanı) alabilecek hocalar. E-posta adresleri hocaların resmi sayfalarından alınmıştır. '
           '"Hazır e-postayı aç" butonu e-posta uygulamanda taslağı açar; göndermeden önce CV ve transkriptini eklemeyi, metni kişiselleştirmeyi unutma.</p>']
    gruplar = {}
    for p in profs:
        gruplar.setdefault(p.get("grup") or "Diğer", []).append(p)
    for g, liste in gruplar.items():
        liste.sort(key=lambda p: (not p.get("aliyor"), p.get("ulke") != "Kanada", p.get("universite") or ""))
        out.append(f'<h3>{e(g)}</h3><div class="grid">')
        for p in liste:
            konu, govde = mail(p)
            href = f"mailto:{p['email']}?subject={quote(konu)}&body={quote(govde)}" if p.get("email") else ""
            linkler = [f'<a href="{e(p.get("profil_url"))}" target="_blank" rel="noopener">Profil</a>'] if p.get("profil_url") else []
            if p.get("lab_url"):
                linkler.append(f'<a href="{e(p["lab_url"])}" target="_blank" rel="noopener">Laboratuvar</a>')
            alim = f'<p><b>Öğrenci alımı:</b> {e(p["alim_durumu"])}</p>' if p.get("alim_durumu") else ""
            buton = (f'<a class="mailbtn" href="{e(href)}">✉️ Hazır e-postayı aç</a>'
                     f'<details><summary>E-posta metnini göster</summary><p><b>Konu:</b> {e(konu)}</p>'
                     f'<pre class="mailtxt">{e(govde)}</pre></details>') if href else ""
            rozet = ' <span class="badge new">ÖĞRENCİ ARIYOR</span>' if p.get("aliyor") else ""
            out.append(f"""<article class="card"><span class="tag">{e(p.get('ulke'))}</span>{rozet}
<h3>{e(p.get('ad'))}</h3><p class="info">{e(p.get('unvan'))} · {e(p.get('bolum'))}, {e(p.get('universite'))} · {e(p.get('sehir'))}</p>
<p><b>Çalışma alanı:</b> {e(p.get('alan'))}</p><p><b>Neden sen:</b> {e(p.get('uyum_nedeni'))}</p>{alim}
<p><b>E-posta:</b> <a href="mailto:{e(p.get('email'))}">{e(p.get('email'))}</a></p>
<div class="src">{' · '.join(linkler)}</div>{buton}</article>""")
        out.append("</div>")
    out.append("</section>")
    return "\n".join(out)

def build(daily_path):
    now = datetime.now(TZ)
    today = now.date()
    iso = today.isoformat()
    daily = load(daily_path, {})
    news = daily.get("news", {})
    ist = daily.get("istanbul", {})
    programs = load(os.path.join(ROOT, "data/programs.json"), {"programs": []})["programs"]
    events_all = load(os.path.join(ROOT, "data/events.json"), {"events": []})["events"]

    # Etkinlikler: yalnızca bugün ve sonrası; başvuru son tarihine (boşlar sonda), sonra tarihe göre
    events = [x for x in events_all if (not x.get("tarih") or x["tarih"] >= iso)
              and not (x.get("basvuru_son") and x["basvuru_son"] < iso)]
    events.sort(key=lambda x: (x.get("basvuru_son") is None, x.get("basvuru_son") or "", x.get("tarih") or ""))

    out = [f"""<header><h1>Günlük Bültenim</h1>
<div class="meta">{e(tr_date(today))} · Son güncelleme: {now:%H:%M} (TSİ)</div></header>"""]

    # Fırsat Etkinlikleri
    out.append('<section class="alert"><h2>🎯 Fırsat Etkinlikleri – Yurtdışı Öğrenci Etkinlikleri</h2>')
    def oncelikli(x):
        return any(c in (x.get("yer") or "") for c in ("Almanya", "Hollanda"))
    gruplar = [("🇩🇪🇳🇱 Öncelikli: Almanya ve Hollanda", [x for x in events if oncelikli(x)]),
               ("🌍 Diğer Avrupa", [x for x in events if not oncelikli(x)])]
    if events:
      for gbaslik, gliste in gruplar:
        if not gliste:
            continue
        out.append(f'<h3 class="grp">{e(gbaslik)} <span class="info">({len(gliste)})</span></h3>')
        out.append("<ul>")
        for x in gliste:
            if x.get("tarih"):
                d = date.fromisoformat(x["tarih"])
                kalan = (d - today).days
                k = "Bugün!" if kalan == 0 else f"{kalan} gün kaldı"
            else:
                d, k = None, "tarih henüz açıklanmadı"
            chips = "".join(f'<span class="tag">{e(t)}</span> ' for t in (x.get("tur"), x.get("alan")) if t)
            rows = []
            if x.get("ucret"):
                rows.append(f"<b>Ücret:</b> {e(x['ucret'])}")
            if x.get("destek"):
                rows.append(f"<b>Destek:</b> {e(x['destek'])}")
            bas = ""
            if x.get("basvuru_son"):
                bd = date.fromisoformat(x["basvuru_son"])
                bk = (bd - today).days
                bas = f"<b>Son başvuru:</b> {e(tr_date(bd, False))} · " + ("Başvuru bugün son!" if bk == 0 else f"Başvuruya {bk} gün")
                if bk <= 14:
                    bas += ' <span class="badge soon">BAŞVURU YAKLAŞIYOR</span>'
                rows.append(bas)
            if x.get("kabul"):
                rows.append(f"<b>Kabul/davet mektubu:</b> {e(x['kabul'])}")
            det = "".join(f'<div class="why">{r}</div>' for r in rows)
            out.append(f"""<li><div class="when">{e(x.get('tarih_metin') or (tr_date(d) if d else ''))} · {e(x.get('yer'))} · {k}</div>
<div>{chips}</div>
<div class="title"><a href="{e(x['url'])}" target="_blank" rel="noopener">{e(x['baslik'])}</a></div>
{det}<div class="why"><b>Neden önemli:</b> {e(x.get('neden_onemli'))}</div>
<div class="src">{e(x.get('kaynak'))}</div></li>""")
        out.append("</ul>")
    else:
        out.append("<p>Şu an kayıtlı yaklaşan etkinlik yok.</p>")
    out.append("</section>")

    # Staj İlanları (data/internships.json, 3 günde bir ayrı görevle güncellenir)
    out.append(render_internships(today))

    # Dünün Özeti
    out.append(f"<section><h2>📰 Dünün Özeti <span class='info'>({e(tr_date(date.fromordinal(today.toordinal()-1)))})</span></h2>")
    kur = news.get("kur")
    if kur:
        out.append(f"""<div class="kur"><div>USD/TRY <b>{e(kur.get('usd_try'))}</b></div>
<div>EUR/TRY <b>{e(kur.get('eur_try'))}</b></div>
<div class="src" style="align-self:center">Kaynak: <a href="{e(kur.get('url'))}" target="_blank" rel="noopener">{e(kur.get('kaynak'))}</a>{(' · ' + e(kur.get('not'))) if kur.get('not') else ''}</div></div>""")
    out.append('<div class="grid">')
    for n in news.get("items", []):
        out.append(f"""<article class="card"><span class="tag">{e(n.get('kategori'))}</span>
<h3>{e(n.get('baslik'))}</h3><p>{e(n.get('ozet'))}</p>
<div class="src">Kaynak: <a href="{e(n.get('url'))}" target="_blank" rel="noopener">{e(n.get('kaynak'))}</a></div></article>""")
    out.append("</div></section>")

    # Bugün İstanbul'da
    out.append("<section><h2>🌉 Bugün İstanbul'da</h2><div class='grid'>")
    for x in ist.get("items", []):
        bits = [b for b in (x.get("saat"), x.get("mekan"), x.get("ucret")) if b]
        out.append(f"""<article class="card"><span class="tag">{e(x.get('tur'))}</span>
<h3>{e(x.get('baslik'))}</h3><p>{e(x.get('aciklama'))}</p>
<div class="src">{' · '.join(e(b) for b in bits)}</div>
<div class="src"><a href="{e(x.get('url'))}" target="_blank" rel="noopener">Detay ve bilet →</a></div></article>""")
    out.append("</div></section>")

    # Yüksek Lisans
    ULKE_SIRA = {"Almanya": 0, "Hollanda": 1, "Belçika": 2}
    def key(p):
        # Almanya > Hollanda > Belçika; ülke içinde: TUM Management, IELTS gerekmeyen, transkript uyumu yüksek, yakın son tarih
        d = p.get("son_tarih")
        kapali = bool(d and d < iso)
        return (kapali, ULKE_SIRA.get(p.get("ulke"), 9),
                0 if (p.get("id") or "").startswith("tum-management") else 1,
                0 if p.get("ielts_gerekmez") is True else 1,
                -(p.get("uyum") or 0), d or "9999")
    programs = sorted(programs, key=key)
    def uyum_html(p):
        u = p.get("uyum")
        if not u:
            return "–"
        return f'<b>{"★" * u}{"☆" * (5 - u)}</b><br><span class="info">{e(p.get("uyum_not") or "")}</span>'
    def ielts_html(p):
        g = p.get("ielts_gerekmez")
        etiket = {True: '<span class="badge new">IELTS gerekmeyebilir</span>', False: '<span class="badge wait">IELTS/TOEFL gerekli</span>'}.get(g, '<span class="badge wait">Belirsiz</span>')
        return f'{etiket}<br><span class="info">{e(p.get("ingilizce_kanit") or "")}</span>'
    out.append("""<section><h2>🎓 Yüksek Lisans Programları</h2>
<p class="info">Sıralama: önce Almanya, sonra Hollanda, sonra Belçika · ülke içinde TUM Management, IELTS istemeyenler ve transkript uyumu (★) yüksek olanlar önce ·
Son tarihler non-EU (uluslararası) başvurular içindir; başvurmadan önce resmi sayfadan teyit edin.</p>
<div class="filters"><button class="on" data-f="all">Tümü</button><button data-f="Almanya">Almanya</button>
<button data-f="Hollanda">Hollanda</button><button data-f="Belçika">Belçika</button><button data-f="Geomatik">Geomatik</button>
<button data-f="İnşaat">İnşaat</button><button data-f="Ulaştırma">Ulaştırma</button>
<button data-f="Management">Management</button></div>
<div class="tablewrap"><table id="prog"><thead><tr><th>Üniversite</th><th>Program</th><th>Ülke/Şehir</th><th>Dil</th>
<th>Transkript uyumu</th><th>IELTS gerekli mi?</th><th>Başvuru dönemi / son tarih</th><th>Harç ücreti</th><th>Gerekli belgeler</th><th>Link</th></tr></thead><tbody>""")
    for p in programs:
        d = p.get("son_tarih")
        badge, cls = "", ""
        if d:
            kalan = (date.fromisoformat(d) - today).days
            if kalan < 0:
                badge, cls = '<br><span class="badge closed">Kapandı</span>', "closed"
            elif kalan <= 30:
                badge = f'<br><span class="badge soon">YAKLAŞIYOR · {kalan} gün</span>'
        out.append(f"""<tr class="{cls}" data-ulke="{e(p.get('ulke'))}" data-kat="{e(p.get('kategori'))}">
<td>{e(p.get('universite'))}</td><td><b>{e(p.get('program'))}</b><br><span class="tag">{e(p.get('kategori'))}</span></td>
<td>{e(p.get('ulke'))} / {e(p.get('sehir'))}</td><td>{e(p.get('dil'))}</td>
<td>{uyum_html(p)}</td><td>{ielts_html(p)}</td>
<td>{e(p.get('basvuru_donemi'))}{badge}</td><td>{e(p.get('harc'))}</td><td>{e(p.get('belgeler'))}</td>
<td><a href="{e(p.get('url'))}" target="_blank" rel="noopener">Sayfa</a></td></tr>""")
    out.append(f"</tbody></table></div><p class='info'>{len(programs)} program listeleniyor.</p></section>")
    out.append(render_professors())
    out.append(f"<script>{JS}</script>")
    out.append('<footer><a href="ROOTarchive/index.html">📚 Arşiv – önceki bültenler</a></footer>')

    body = "\n".join(out)
    title = f"Günlük Bültenim – {tr_date(today, False)}"
    os.makedirs(os.path.join(ROOT, "archive"), exist_ok=True)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page(title, body.replace("ROOTarchive/", "archive/")))
    with open(os.path.join(ROOT, "archive", f"{iso}.html"), "w", encoding="utf-8") as f:
        f.write(page(title, body.replace("ROOTarchive/", "")))

    days = sorted((os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "archive/????-??-??.html"))), reverse=True)
    items = "".join(f'<li><a href="{d}.html">{e(tr_date(date.fromisoformat(d)))}</a></li>' for d in days)
    with open(os.path.join(ROOT, "archive", "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Arşiv – Günlük Bültenim", f"""<header><h1>Arşiv</h1><div class="meta">Günlük Bültenim – tüm günler</div></header>
<p><a href="../index.html">← Bugünün bülteni</a></p><ul class="arch">{items}</ul>"""))
    open(os.path.join(ROOT, ".nojekyll"), "a").close()


if __name__ == "__main__":
    build(sys.argv[1])
