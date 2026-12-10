"""Builds every SVG card used by the GitHub profile README.

Usage: python3 -I tools/build.py <icons_dir> <portfolio_public_dir> <out_dir>
  icons_dir            simple-icons SVGs (flutter.svg, shopify.svg, ...)
  portfolio_public_dir ramniwas08.github.io/public (photo + store-assets icons)
  out_dir              where the SVGs are written (assets/)
"""
import base64, html, os, re, subprocess, sys, tempfile

ICONS, PUB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)

# ---------- design tokens ----------
BG0, BG1 = "#070B16", "#0C1224"
CARD, CARD2 = "#0E1428", "#121A33"
LINE = "#FFFFFF"
TEXT, MUTED, DIM = "#EEF2FF", "#9AA6C6", "#5F6B8C"
CYAN, GREEN, VIOLET, AMBER = "#47C5FB", "#95BF47", "#8B7CFF", "#F5B454"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

BRAND = {
    "flutter": "#47C5FB", "dart": "#0175C2", "firebase": "#FFCA28", "androidstudio": "#3DDC84",
    "swift": "#F05138", "kotlin": "#7F52FF", "shopify": "#95BF47", "graphql": "#E10098",
    "nextdotjs": "#FFFFFF", "react": "#61DAFB", "typescript": "#3178C6", "nodedotjs": "#5FA04E",
    "tailwindcss": "#06B6D4", "python": "#3776AB", "git": "#F05032", "github": "#FFFFFF",
    "figma": "#F24E1E", "gmail": "#EA4335", "whatsapp": "#25D366", "instagram": "#E4405F",
    "googleplay": "#FFFFFF", "apple": "#FFFFFF", "appstore": "#0D96F6",
}


def e(s):
    return html.escape(s, quote=True)


def icon_path(name):
    svg = open(os.path.join(ICONS, f"{name}.svg"), encoding="utf-8").read()
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def icon(name, x, y, size, color=None):
    """A simple-icons glyph (24x24 viewBox) placed at x,y and scaled to size."""
    s = size / 24
    return (f'<path transform="translate({x} {y}) scale({s:.4f})" '
            f'd="{icon_path(name)}" fill="{color or BRAND[name]}"/>')


def img_data(path, max_px=None):
    if max_px:
        tmp = tempfile.mktemp(suffix=".jpg")
        subprocess.run(["sips", "-Z", str(max_px), "-s", "formatOptions", "82", path, "--out", tmp],
                       check=True, capture_output=True)
        path = tmp
    b = base64.b64encode(open(path, "rb").read()).decode()
    return f"data:image/jpeg;base64,{b}"


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


COMMON_CSS = f"""
.s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
.fl{{animation:fl 7s ease-in-out infinite}} .fl2{{animation:fl 9s ease-in-out infinite reverse}}
@keyframes fl{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-10px)}}}}
.drift{{animation:drift 14s ease-in-out infinite}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(40px,-25px)}}}}
.in{{opacity:0;animation:in 1s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes in{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
.d1{{animation-delay:.1s}}.d2{{animation-delay:.3s}}.d3{{animation-delay:.5s}}.d4{{animation-delay:.7s}}.d5{{animation-delay:.9s}}
.pulse{{animation:pulse 2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.shine{{animation:shine 6s ease-in-out infinite}}
@keyframes shine{{0%{{transform:translateX(-400px)}}60%,100%{{transform:translateX(1400px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
"""


def svg_doc(w, h, body, label, extra_defs="", css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG0}"/></linearGradient>
<linearGradient id="card" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CARD2}"/><stop offset="1" stop-color="{CARD}"/></linearGradient>
<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".4" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".12"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#fff" fill-opacity=".06"/></pattern>
{extra_defs}
<style>{COMMON_CSS}{css}</style>
</defs>
{body}
</svg>
'''


def frame(w, h, r=24, dots=True):
    """Card background: gradient, dot texture, glass edge."""
    out = f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'
    out += f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#card)"/>'
    if dots:
        out += f'<rect width="{w}" height="{h}" fill="url(#dots)"/>'
    return out


def frame_end(w, h, r=24):
    return (f'</g><rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="none" '
            f'stroke="url(#edge)" stroke-width="1.5"/>')


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print(f"{name:28s} {len(content)//1024:4d} KB")


# =====================================================================
# HERO
# =====================================================================
def hero():
    W, H = 1200, 520
    photo = img_data(os.path.join(PUB, "ramniwas-saharan.jpg"), 520)
    app_icons = [
        "ios-6758565065-icon.jpg", "android-com.watchcoins.watchcoins-icon.jpg",
        "android-com.loot-hub.loot-hub-icon.jpg", "ios-6775130586-icon.jpg", "ios-6777655450-icon.jpg",
    ]
    defs = f'''
<radialGradient id="g1" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".45"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".45"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="g3" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GREEN}" stop-opacity=".3"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<linearGradient id="nameG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="{BG0}" stop-opacity="0"/><stop offset="1" stop-color="{BG0}" stop-opacity=".85"/></linearGradient>
<clipPath id="ph"><rect x="0" y="0" width="300" height="370" rx="28"/></clipPath>
<clipPath id="ic"><rect width="44" height="44" rx="11"/></clipPath>
'''
    css = """
.role{opacity:0;animation:role 12s infinite}
.r2{animation-delay:3s}.r3{animation-delay:6s}.r4{animation-delay:9s}
@keyframes role{0%{opacity:0;transform:translateY(10px)}3%,22%{opacity:1;transform:none}25%,100%{opacity:0;transform:translateY(-10px)}}
.caret{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
.ring{animation:spin 18s linear infinite;transform-origin:150px 185px}
@keyframes spin{to{transform:rotate(360deg)}}
"""
    b = f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath><g clip-path="url(#clip)">'
    b += f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#dots)"/>'
    b += '<g class="drift"><circle cx="980" cy="90" r="300" fill="url(#g2)"/></g>'
    b += '<g class="drift" style="animation-delay:-5s"><circle cx="150" cy="520" r="300" fill="url(#g1)"/></g>'
    b += '<circle cx="720" cy="470" r="220" fill="url(#g3)"/>'
    b += f'<rect class="shine" x="0" y="0" width="300" height="{H}" fill="url(#sh)"/>'

    # ---- left copy
    b += '<g class="s">'
    b += f'''<g class="in d1"><rect x="64" y="64" width="250" height="36" rx="18" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".12"/>
<circle class="pulse" cx="86" cy="82" r="5" fill="#3DDC84"/><circle cx="86" cy="82" r="9" fill="#3DDC84" fill-opacity=".2"/>
<text x="102" y="87" class="m" font-size="13.5" fill="{TEXT}">Open to freelance work</text></g>'''
    b += f'<text class="in d2" x="60" y="178" font-size="76" font-weight="800" letter-spacing="-3" fill="{TEXT}">Ramniwas</text>'
    b += f'<text class="in d2" x="60" y="258" font-size="76" font-weight="800" letter-spacing="-3" fill="url(#nameG)">Saharan</text>'
    roles = ["Flutter apps for Android &amp; iOS", "Shopify apps, themes &amp; Liquid",
             "Pixel-careful mobile UI", "Next.js &amp; Node for the web"]
    b += f'<g class="in d3"><text x="64" y="316" class="m" font-size="20" fill="{GREEN}">~/</text>'
    for i, r in enumerate(roles):
        cls = "role" + (f" r{i+1}" if i else "")
        b += f'<text class="{cls} m" x="96" y="316" font-size="20" fill="{TEXT}">{r}<tspan class="caret" fill="{CYAN}">▍</tspan></text>'
    b += '</g>'
    # stats row
    stats = [("5", "apps live on the stores"), ("2", "Android + iOS"), ("Shopify", "apps &amp; themes")]
    b += '<g class="in d4">'
    for i, (big, small) in enumerate(stats):
        x = 64 + i * 192
        b += f'<rect x="{x}" y="356" width="178" height="78" rx="16" fill="#fff" fill-opacity=".04" stroke="#fff" stroke-opacity=".09"/>'
        b += f'<text x="{x+18}" y="392" font-size="26" font-weight="800" fill="{TEXT}">{big}</text>'
        b += f'<text x="{x+18}" y="417" font-size="13" fill="{MUTED}">{small}</text>'
    b += '</g>'
    b += f'<text class="in d5" x="64" y="476" font-size="14" fill="{MUTED}">📍 Jaipur, India   ·   Flutter developer @ Axis Web Art   ·   ramniwas08.github.io</text>'
    b += '</g>'

    # ---- right: portrait
    px, py = 820, 72
    b += f'<g transform="translate({px} {py})"><g class="in d2">'
    b += '<g class="ring"><circle cx="150" cy="185" r="232" fill="none" stroke="url(#nameG)" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="4 10"/></g>'
    b += f'<rect x="-6" y="-6" width="312" height="382" rx="33" fill="none" stroke="url(#nameG)" stroke-width="2" stroke-opacity=".8"/>'
    b += f'<g clip-path="url(#ph)"><image href="{photo}" x="-40" y="-8" width="380" height="460" preserveAspectRatio="xMidYMin slice"/>'
    b += '<rect width="300" height="370" fill="url(#fade)"/></g>'
    b += '</g></g>'

    # floating chip: app icons
    b += f'<g transform="translate(676 336)"><g class="fl"><g class="in d4">'
    b += f'<rect width="290" height="100" rx="20" fill="{CARD2}" fill-opacity=".92" stroke="#fff" stroke-opacity=".14"/>'
    b += f'<text x="18" y="30" class="s" font-size="12.5" fill="{MUTED}">Live on Google Play &amp; App Store</text>'
    for i, ic in enumerate(app_icons):
        d = img_data(os.path.join(PUB, "store-assets", ic))
        b += (f'<g transform="translate({18 + i*52} 44)"><rect x="-2" y="-2" width="48" height="48" rx="13" fill="{CARD2}"/>'
              f'<g clip-path="url(#ic)"><image href="{d}" width="44" height="44"/></g></g>')
    b += '</g></g></g>'

    # floating chip: code
    b += f'<g transform="translate(1010 40)"><g class="fl2"><g class="in d5">'
    b += f'<rect width="166" height="104" rx="18" fill="{CARD2}" fill-opacity=".94" stroke="#fff" stroke-opacity=".14"/>'
    b += '<circle cx="18" cy="18" r="4" fill="#FF5F57"/><circle cx="31" cy="18" r="4" fill="#FEBC2E"/><circle cx="44" cy="18" r="4" fill="#28C840"/>'
    b += icon("flutter", 136, 10, 16)
    code = [(f'<tspan fill="{VIOLET}">class</tspan> <tspan fill="{CYAN}">App</tspan>', 44),
            (f'<tspan fill="{VIOLET}">  build</tspan>(ctx) =&gt;', 62),
            (f'<tspan fill="{GREEN}">   Scaffold</tspan>(', 80),
            (f'<tspan fill="{AMBER}">     ship</tspan>: <tspan fill="{CYAN}">true</tspan>);', 96)]
    for c, y in code:
        b += f'<text x="14" y="{y}" class="m" font-size="11" fill="{TEXT}">{c}</text>'
    b += '</g></g></g>'

    # floating chip: shopify
    b += f'<g transform="translate(1052 400)"><g class="fl"><g class="in d5">'
    b += f'<rect width="128" height="52" rx="16" fill="{CARD2}" fill-opacity=".94" stroke="#fff" stroke-opacity=".14"/>'
    b += icon("shopify", 14, 14, 24)
    b += f'<text x="46" y="32" class="s" font-size="14" font-weight="700" fill="{TEXT}">Shopify</text>'
    b += '</g></g></g>'

    b += '</g>'
    b += f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="28" fill="none" stroke="url(#edge)" stroke-width="1.5"/>'
    write("hero.svg", svg_doc(W, H, b, "Ramniwas Saharan, Flutter and Shopify developer in Jaipur", defs, css))


# =====================================================================
# CONTACT BUTTONS
# =====================================================================
def buttons():
    items = [
        ("btn-portfolio.svg", "globe", CYAN, "Portfolio", "ramniwas08.github.io"),
        ("btn-email.svg", "gmail", BRAND["gmail"], "Email", "Say hello"),
        ("btn-whatsapp.svg", "whatsapp", BRAND["whatsapp"], "WhatsApp", "+91 74248 91134"),
        ("btn-instagram.svg", "instagram", BRAND["instagram"], "Instagram", "@ramniwas_s08"),
    ]
    W, H = 290, 76
    for fname, ic, color, title, sub in items:
        b = frame(W, H, 20, dots=False)
        b += f'<rect width="{W}" height="{H}" fill="{color}" fill-opacity=".05"/>'
        b += f'<rect x="14" y="14" width="48" height="48" rx="14" fill="{color}" fill-opacity=".14" stroke="{color}" stroke-opacity=".35"/>'
        if ic == "globe":
            b += (f'<g transform="translate(26 26)" fill="none" stroke="{color}" stroke-width="2">'
                  '<circle cx="12" cy="12" r="10.5"/><ellipse cx="12" cy="12" rx="4.5" ry="10.5"/>'
                  '<path d="M1.5 12h21M3.5 6.5h17M3.5 17.5h17"/></g>')
        else:
            b += icon(ic, 26, 26, 24, color)
        b += f'<text x="78" y="34" class="s" font-size="16" font-weight="700" fill="{TEXT}">{e(title)}</text>'
        b += f'<text x="78" y="55" class="s" font-size="13" fill="{MUTED}">{e(sub)}</text>'
        b += f'<path d="M{W-34} {H/2+5} l10 -10 M{W-31} {H/2-5} h7 v7" stroke="{MUTED}" stroke-width="2" fill="none" stroke-linecap="round"/>'
        b += frame_end(W, H, 20)
        write(fname, svg_doc(W, H, b, f"{title}: {sub}"))


# =====================================================================
# SECTION HEADERS
# =====================================================================
def headers():
    items = [
        ("h-apps.svg", "01", "SHIPPED", "Apps live on the stores", "Built end to end in Flutter: design, code, store release"),
        ("h-shopify.svg", "02", "COMMERCE", "Shopify apps & themes", "Tools that help merchants sell more"),
        ("h-stack.svg", "03", "TOOLKIT", "What I build with", "The stack I reach for every day"),
        ("h-activity.svg", "04", "ACTIVITY", "Contribution graph", "Eaten daily by a very hungry snake"),
    ]
    W, H = 1200, 120
    for fname, num, kicker, title, sub in items:
        b = f'<text x="2" y="30" class="m" font-size="14" fill="{CYAN}" letter-spacing="3">{num}  /  {kicker}</text>'
        b += f'<text x="0" y="76" class="s" font-size="38" font-weight="800" letter-spacing="-1" fill="{TEXT}">{e(title)}</text>'
        b += f'<text x="2" y="104" class="s" font-size="15" fill="{MUTED}">{e(sub)}</text>'
        b += f'<rect x="760" y="68" width="440" height="2" rx="1" fill="url(#acc)" opacity=".5"/>'
        write(fname, svg_doc(W, H, b, title))


# =====================================================================
# APP CARDS
# =====================================================================
APPS = [
    ("tapcardo", "TapCardo / ScratchGo", "Rewards · Daily engagement", "ios-6758565065-icon.jpg",
     "Scratch cards, virtual coins and gift-card redemption, with daily games and challenges.", ["App Store", "Google Play"], CYAN),
    ("watchcoins", "WatchCoins", "Rewards · Entertainment", "android-com.watchcoins.watchcoins-icon.jpg",
     "Rewarded videos, a daily spin, offerwall tasks, referrals and a full coin history.", ["Google Play"], GREEN),
    ("loothub", "Loot Hub", "Games · Daily activities", "android-com.loot-hub.loot-hub-icon.jpg",
     "Casual mini-games, daily tasks and bonuses, with a progress dashboard and Google sign-in.", ["Google Play"], AMBER),
    ("hrj", "HRJ School Bani", "Education · School app", "ios-6775130586-icon.jpg",
     "Attendance, homework, fees, online exams and notices for students, parents and staff.", ["App Store"], VIOLET),
    ("dss", "Dream Science School", "Education · School management", "ios-6777655450-icon.jpg",
     "Separate portals for students, parents, teachers and drivers: QR check-in, exams, transport.", ["App Store"], "#5AA2FF"),
]


def store_pill(x, y, label):
    ic = "googleplay" if label == "Google Play" else "apple"
    w = 128 if label == "Google Play" else 116
    s = f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".14"/>'
    s += icon(ic, x + 13, y + 9, 16, "#FFFFFF")
    s += f'<text x="{x+37}" y="{y+22}" class="s" font-size="13" font-weight="600" fill="{TEXT}">{label}</text>'
    return s, w


def app_cards():
    W, H = 590, 250
    defs = '<clipPath id="ic"><rect width="84" height="84" rx="22"/></clipPath>'
    for slug, name, cat, ic, summary, stores, tone in APPS:
        d = img_data(os.path.join(PUB, "store-assets", ic))
        extra = defs + (f'<radialGradient id="tone" cx="1" cy="0" r="1"><stop offset="0" stop-color="{tone}" stop-opacity=".28"/>'
                        f'<stop offset="1" stop-color="{tone}" stop-opacity="0"/></radialGradient>')
        b = frame(W, H)
        b += f'<rect width="{W}" height="{H}" fill="url(#tone)"/>'
        b += f'<rect x="0" y="0" width="{W}" height="3" fill="{tone}" opacity=".9"/>'
        b += f'<g transform="translate(30 32)"><rect x="-3" y="-3" width="90" height="90" rx="25" fill="none" stroke="{tone}" stroke-opacity=".5"/>'
        b += f'<g clip-path="url(#ic)"><image href="{d}" width="84" height="84"/></g></g>'
        b += f'<text x="136" y="66" class="s" font-size="25" font-weight="800" letter-spacing="-.5" fill="{TEXT}">{e(name)}</text>'
        b += f'<text x="137" y="94" class="m" font-size="12.5" fill="{tone}" letter-spacing=".5">{e(cat.upper())}</text>'
        for i, line in enumerate(wrap(summary, 64)[:2]):
            b += f'<text x="30" y="{150 + i*22}" class="s" font-size="15" fill="{MUTED}">{e(line)}</text>'
        x = 30
        for st in stores:
            s, w = store_pill(x, 188, st)
            b += s
            x += w + 10
        b += f'<circle cx="{W-44}" cy="48" r="18" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".14"/>'
        b += f'<path d="M{W-49} {53} l10 -10 M{W-46} 43 h7 v7" stroke="{TEXT}" stroke-width="2" fill="none" stroke-linecap="round"/>'
        b += frame_end(W, H)
        write(f"app-{slug}.svg", svg_doc(W, H, b, f"{name}: {summary}", extra))

    # "see all" card to complete the grid
    b = frame(W, H)
    b += (f'<radialGradient id="x" cx="0" cy="1" r="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/>'
          f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" fill="url(#x)"/>')
    b += f'<text x="30" y="70" class="m" font-size="13" fill="{CYAN}" letter-spacing="2">PORTFOLIO</text>'
    b += f'<text x="30" y="118" class="s" font-size="30" font-weight="800" letter-spacing="-1" fill="{TEXT}">See every app, with</text>'
    b += f'<text x="30" y="156" class="s" font-size="30" font-weight="800" letter-spacing="-1" fill="url(#acc)">screenshots &amp; details</text>'
    b += f'<text x="30" y="204" class="s" font-size="15" fill="{MUTED}">ramniwas08.github.io  →</text>'
    b += f'<circle cx="{W-80}" cy="{H/2}" r="44" fill="#fff" fill-opacity=".05" stroke="url(#acc)" stroke-width="2"/>'
    b += f'<path d="M{W-92} {H/2+12} l24 -24 M{W-86} {H/2-12} h18 v18" stroke="{TEXT}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    b += frame_end(W, H)
    write("app-all.svg", svg_doc(W, H, b, "See all apps on my portfolio"))


# =====================================================================
# SHOPIFY
# =====================================================================
def shopify():
    W, H = 1200, 330
    shot = img_data(os.path.join(PUB, "packly-store.jpg"), 1000)
    pk_icon = img_data(os.path.join(PUB, "store-assets", "shopify-packly-2-icon.jpg"))
    defs = ('<clipPath id="shot"><rect width="560" height="270" rx="18"/></clipPath>'
            '<clipPath id="pki"><rect width="56" height="56" rx="15"/></clipPath>'
            f'<radialGradient id="gg" cx="0" cy="0" r="1"><stop offset="0" stop-color="{GREEN}" stop-opacity=".3"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>')
    b = frame(W, H)
    b += f'<rect width="{W}" height="{H}" fill="url(#gg)"/>'
    b += f'<g transform="translate(36 40)"><g clip-path="url(#pki)"><image href="{pk_icon}" width="56" height="56"/></g></g>'
    b += f'<text x="108" y="64" class="s" font-size="30" font-weight="800" letter-spacing="-1" fill="{TEXT}">Packly</text>'
    b += f'<text x="109" y="88" class="m" font-size="12.5" fill="{GREEN}" letter-spacing=".5">SHOPIFY APP · BUNDLES &amp; MULTIPACKS</text>'
    lines = wrap("A bundle and pack builder for Shopify. Merchants set up fixed multipacks or let shoppers build their own pack, and average order value goes up.", 58)
    for i, line in enumerate(lines):
        b += f'<text x="36" y="{140 + i*24}" class="s" font-size="16" fill="{MUTED}">{e(line)}</text>'
    feats = ["Fixed multipacks", "Build-your-own packs", "Theme app blocks"]
    x = 36
    for f in feats:
        w = 24 + len(f) * 7.6
        b += f'<rect x="{x}" y="226" width="{w:.0f}" height="32" rx="16" fill="{GREEN}" fill-opacity=".1" stroke="{GREEN}" stroke-opacity=".35"/>'
        b += f'<text x="{x+12}" y="247" class="s" font-size="13" font-weight="600" fill="{GREEN}">{f}</text>'
        x += w + 10
    b += f'<text x="36" y="294" class="s" font-size="14" fill="{TEXT}">View the app page  →</text>'
    b += f'<g transform="translate(610 30)"><rect x="-1" y="-1" width="562" height="272" rx="19" fill="none" stroke="#fff" stroke-opacity=".18"/>'
    b += f'<g clip-path="url(#shot)"><image href="{shot}" x="0" y="0" width="560" height="270" preserveAspectRatio="xMidYMid slice"/></g></g>'
    b += frame_end(W, H)
    write("shop-packly.svg", svg_doc(W, H, b, "Packly, a Shopify bundle and multipack builder", defs))

    # Aurelien theme
    W2, H2 = 1200, 200
    b = frame(W2, H2)
    b += (f'<radialGradient id="ag" cx="1" cy="1" r="1"><stop offset="0" stop-color="{AMBER}" stop-opacity=".22"/>'
          f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient><rect width="{W2}" height="{H2}" fill="url(#ag)"/>')
    b += f'<rect x="36" y="40" width="56" height="56" rx="15" fill="{AMBER}" fill-opacity=".14" stroke="{AMBER}" stroke-opacity=".4"/>'
    b += f'<text x="64" y="80" text-anchor="middle" font-family="Georgia,serif" font-size="30" font-style="italic" fill="{AMBER}">A</text>'
    b += f'<text x="108" y="64" class="s" font-size="30" font-weight="800" letter-spacing="-1" fill="{TEXT}">Aurelien theme</text>'
    b += f'<text x="109" y="88" class="m" font-size="12.5" fill="{AMBER}" letter-spacing=".5">SHOPIFY THEME · MERCHANT GUIDE</text>'
    b += f'<text x="36" y="140" class="s" font-size="16" fill="{MUTED}">A premium storefront theme, with public setup docs and a support form for merchants.</text>'
    b += f'<text x="36" y="170" class="s" font-size="14" fill="{TEXT}">Read the guide  →</text>'
    # mini storefront mockup
    mx = 820
    b += f'<g transform="translate({mx} 28)"><rect width="340" height="144" rx="14" fill="{BG0}" stroke="#fff" stroke-opacity=".14"/>'
    b += '<circle cx="14" cy="13" r="3.5" fill="#FF5F57"/><circle cx="26" cy="13" r="3.5" fill="#FEBC2E"/><circle cx="38" cy="13" r="3.5" fill="#28C840"/>'
    b += f'<rect x="14" y="30" width="312" height="50" rx="8" fill="{AMBER}" fill-opacity=".16"/>'
    b += f'<text x="28" y="61" font-family="Georgia,serif" font-size="17" font-style="italic" fill="{AMBER}">Aurelien</text>'
    for i in range(4):
        b += f'<rect x="{14 + i*80}" y="90" width="72" height="40" rx="6" fill="#fff" fill-opacity=".06"/>'
    b += '</g>'
    b += frame_end(W2, H2)
    write("shop-aurelien.svg", svg_doc(W2, H2, b, "Aurelien Shopify theme guide"))


# =====================================================================
# STACK
# =====================================================================
def stack():
    W, H = 1200, 360
    cols = [
        ("Mobile", CYAN, [("flutter", "Flutter"), ("dart", "Dart"), ("firebase", "Firebase"),
                          ("androidstudio", "Android"), ("swift", "Swift"), ("kotlin", "Kotlin")]),
        ("Commerce", GREEN, [("shopify", "Shopify"), ("_liquid", "Liquid"), ("_polaris", "Polaris"),
                             ("graphql", "GraphQL"), ("_remix", "App Bridge"), ("figma", "Figma")]),
        ("Web & tools", VIOLET, [("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"),
                                 ("nodedotjs", "Node.js"), ("tailwindcss", "Tailwind"), ("git", "Git")]),
    ]
    b = frame(W, H)
    cw = (W - 72 - 48) / 3
    for ci, (title, color, items) in enumerate(cols):
        x0 = 36 + ci * (cw + 24)
        b += f'<rect x="{x0:.0f}" y="30" width="{cw:.0f}" height="300" rx="20" fill="#fff" fill-opacity=".025" stroke="#fff" stroke-opacity=".07"/>'
        b += f'<circle cx="{x0+26:.0f}" cy="62" r="5" fill="{color}"/>'
        b += f'<text x="{x0+40:.0f}" y="68" class="s" font-size="17" font-weight="700" fill="{TEXT}">{e(title)}</text>'
        for i, (ic, label) in enumerate(items):
            r, c = divmod(i, 3)
            tx = x0 + 22 + c * ((cw - 44) / 3)
            ty = 96 + r * 116
            tw = (cw - 44) / 3 - 12
            b += f'<rect x="{tx:.0f}" y="{ty}" width="{tw:.0f}" height="100" rx="16" fill="{CARD2}" stroke="#fff" stroke-opacity=".08"/>'
            cx = tx + tw / 2
            if ic.startswith("_"):
                glyph = {"_liquid": "{%", "_polaris": "P", "_remix": "AB"}[ic]
                b += (f'<text x="{cx:.0f}" y="{ty+52}" text-anchor="middle" class="m" font-size="24" font-weight="700" '
                      f'fill="{GREEN}">{e(glyph)}</text>')
            else:
                b += icon(ic, cx - 17, ty + 20, 34)
            b += f'<text x="{cx:.0f}" y="{ty+82}" text-anchor="middle" class="s" font-size="13" fill="{MUTED}">{e(label)}</text>'
    b += frame_end(W, H)
    write("stack.svg", svg_doc(W, H, b, "Tech stack: Flutter, Dart, Firebase, Shopify, Liquid, GraphQL, Next.js, React, TypeScript, Node.js"))


# =====================================================================
# CTA
# =====================================================================
def cta():
    W, H = 1200, 260
    defs = (f'<radialGradient id="c1" cx=".15" cy=".2" r=".8"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="c2" cx=".9" cy="1" r=".8"><stop offset="0" stop-color="{GREEN}" stop-opacity=".3"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>')
    b = f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath><g clip-path="url(#clip)">'
    b += f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#c1)"/><rect width="{W}" height="{H}" fill="url(#c2)"/>'
    b += f'<rect width="{W}" height="{H}" fill="url(#dots)"/><rect class="shine" x="0" y="0" width="300" height="{H}" fill="url(#sh)"/>'
    b += f'<text x="600" y="78" text-anchor="middle" class="m" font-size="14" fill="{CYAN}" letter-spacing="3">LET\'S BUILD SOMETHING</text>'
    b += f'<text x="600" y="134" text-anchor="middle" class="s" font-size="44" font-weight="800" letter-spacing="-1.5" fill="{TEXT}">Got an app or a Shopify store in mind?</text>'
    b += f'<text x="600" y="170" text-anchor="middle" class="s" font-size="17" fill="{MUTED}">I reply fastest on WhatsApp. Tap here to start a chat.</text>'
    b += f'<rect x="470" y="192" width="260" height="46" rx="23" fill="{BRAND["whatsapp"]}"/>'
    b += icon("whatsapp", 500, 204, 22, "#06210F")
    b += f'<text x="532" y="221" class="s" font-size="16" font-weight="700" fill="#06210F">Chat on WhatsApp</text>'
    b += '</g>'
    b += f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="28" fill="none" stroke="url(#edge)" stroke-width="1.5"/>'
    write("cta.svg", svg_doc(W, H, b, "Got an app or a Shopify store in mind? Chat on WhatsApp", defs))


# =====================================================================
# MOBILE VERSIONS  (served by <picture media="(max-width: 767px)">)
# Designed on a 600px-wide canvas: on a ~360px phone that is ~0.6x,
# so 22px text in these files reads as ~13px on screen.
# =====================================================================
MOUT = os.path.join(OUT, "m")
os.makedirs(MOUT, exist_ok=True)


def mwrite(name, content):
    write(os.path.join("m", name), content)


HERO_DEFS = f'''
<radialGradient id="g1" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".45"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".45"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="g3" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GREEN}" stop-opacity=".3"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<linearGradient id="nameG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="{BG0}" stop-opacity="0"/><stop offset="1" stop-color="{BG0}" stop-opacity=".85"/></linearGradient>
'''
ROLE_CSS = """
.role{opacity:0;animation:role 12s infinite}
.r2{animation-delay:3s}.r3{animation-delay:6s}.r4{animation-delay:9s}
@keyframes role{0%{opacity:0;transform:translateY(10px)}3%,22%{opacity:1;transform:none}25%,100%{opacity:0;transform:translateY(-10px)}}
.caret{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
"""


def m_hero():
    W, H = 600, 1010
    photo = img_data(os.path.join(PUB, "ramniwas-saharan.jpg"), 520)
    icons = ["ios-6758565065-icon.jpg", "android-com.watchcoins.watchcoins-icon.jpg",
             "android-com.loot-hub.loot-hub-icon.jpg", "ios-6775130586-icon.jpg", "ios-6777655450-icon.jpg"]
    defs = HERO_DEFS + ('<clipPath id="ph"><rect width="300" height="340" rx="30"/></clipPath>'
                        '<clipPath id="ic"><rect width="72" height="72" rx="18"/></clipPath>')
    b = f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="30"/></clipPath><g clip-path="url(#clip)">'
    b += f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#dots)"/>'
    b += '<g class="drift"><circle cx="480" cy="120" r="300" fill="url(#g2)"/></g>'
    b += '<g class="drift" style="animation-delay:-5s"><circle cx="60" cy="760" r="300" fill="url(#g1)"/></g>'
    b += '<circle cx="520" cy="960" r="220" fill="url(#g3)"/>'
    # photo
    b += '<g transform="translate(150 50)"><g class="in d1">'
    b += '<rect x="-7" y="-7" width="314" height="354" rx="36" fill="none" stroke="url(#nameG)" stroke-width="2.5"/>'
    b += f'<g clip-path="url(#ph)"><image href="{photo}" x="-40" y="-6" width="380" height="440" preserveAspectRatio="xMidYMin slice"/>'
    b += '<rect width="300" height="340" fill="url(#fade)"/></g></g></g>'
    # flutter chip + shopify chip on the photo
    b += f'<g transform="translate(44 96)"><g class="fl"><g class="in d3"><rect width="132" height="60" rx="18" fill="{CARD2}" fill-opacity=".95" stroke="#fff" stroke-opacity=".16"/>'
    b += icon("flutter", 16, 16, 28) + f'<text x="54" y="38" class="s" font-size="18" font-weight="700" fill="{TEXT}">Flutter</text></g></g></g>'
    b += f'<g transform="translate(418 290)"><g class="fl2"><g class="in d4"><rect width="140" height="60" rx="18" fill="{CARD2}" fill-opacity=".95" stroke="#fff" stroke-opacity=".16"/>'
    b += icon("shopify", 16, 16, 28) + f'<text x="54" y="38" class="s" font-size="18" font-weight="700" fill="{TEXT}">Shopify</text></g></g></g>'
    # copy
    b += '<g class="s">'
    b += f'''<g class="in d2"><rect x="166" y="424" width="268" height="44" rx="22" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".12"/>
<circle class="pulse" cx="192" cy="446" r="6" fill="#3DDC84"/><text x="210" y="452" class="m" font-size="17" fill="{TEXT}">Open to freelance work</text></g>'''
    b += f'<text class="in d2" x="300" y="548" text-anchor="middle" font-size="76" font-weight="800" letter-spacing="-3" fill="{TEXT}">Ramniwas</text>'
    b += f'<text class="in d2" x="300" y="626" text-anchor="middle" font-size="76" font-weight="800" letter-spacing="-3" fill="url(#nameG)">Saharan</text>'
    roles = ["Flutter apps for Android &amp; iOS", "Shopify apps, themes &amp; Liquid",
             "Pixel-careful mobile UI", "Next.js &amp; Node for the web"]
    b += '<g class="in d3">'
    for i, r in enumerate(roles):
        cls = "role" + (f" r{i+1}" if i else "")
        b += f'<text class="{cls} m" x="300" y="680" text-anchor="middle" font-size="22" fill="{TEXT}"><tspan fill="{GREEN}">~/ </tspan>{r}</text>'
    b += '</g>'
    stats = [("5", "apps live"), ("2", "Android + iOS"), ("Shopify", "apps &amp; themes")]
    b += '<g class="in d4">'
    for i, (big, small) in enumerate(stats):
        x = 30 + i * 186
        b += f'<rect x="{x}" y="716" width="168" height="96" rx="20" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".1"/>'
        b += f'<text x="{x+84}" y="760" text-anchor="middle" font-size="30" font-weight="800" fill="{TEXT}">{big}</text>'
        b += f'<text x="{x+84}" y="790" text-anchor="middle" font-size="16" fill="{MUTED}">{small}</text>'
    b += '</g>'
    # app icons
    b += f'<g class="in d5"><rect x="30" y="834" width="540" height="140" rx="24" fill="{CARD2}" fill-opacity=".9" stroke="#fff" stroke-opacity=".12"/>'
    b += f'<text x="300" y="870" text-anchor="middle" font-size="17" fill="{MUTED}">Live on Google Play &amp; App Store  ·  Jaipur</text>'
    for i, ic in enumerate(icons):
        d = img_data(os.path.join(PUB, "store-assets", ic))
        b += f'<g transform="translate({68 + i*96} 888)"><g clip-path="url(#ic)"><image href="{d}" width="72" height="72"/></g></g>'
    b += '</g></g></g>'
    b += f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="30" fill="none" stroke="url(#edge)" stroke-width="1.5"/>'
    mwrite("hero.svg", svg_doc(W, H, b, "Ramniwas Saharan, Flutter and Shopify developer in Jaipur", defs, ROLE_CSS))


def m_buttons():
    items = [("btn-portfolio.svg", "globe", CYAN, "Website"), ("btn-email.svg", "gmail", BRAND["gmail"], "Email"),
             ("btn-whatsapp.svg", "whatsapp", BRAND["whatsapp"], "WhatsApp"),
             ("btn-instagram.svg", "instagram", BRAND["instagram"], "Instagram")]
    W = H = 200
    for fname, ic, color, title in items:
        b = frame(W, H, 32, dots=False)
        b += f'<rect width="{W}" height="{H}" fill="{color}" fill-opacity=".07"/>'
        b += f'<rect x="56" y="30" width="88" height="88" rx="26" fill="{color}" fill-opacity=".16" stroke="{color}" stroke-opacity=".4"/>'
        if ic == "globe":
            b += (f'<g transform="translate(76 50) scale(2)" fill="none" stroke="{color}" stroke-width="1.6">'
                  '<circle cx="12" cy="12" r="10.5"/><ellipse cx="12" cy="12" rx="4.5" ry="10.5"/>'
                  '<path d="M1.5 12h21M3.5 6.5h17M3.5 17.5h17"/></g>')
        else:
            b += icon(ic, 76, 50, 48, color)
        b += f'<text x="100" y="166" text-anchor="middle" class="s" font-size="27" font-weight="700" fill="{TEXT}">{title}</text>'
        b += frame_end(W, H, 32)
        mwrite(fname, svg_doc(W, H, b, title))


def m_headers():
    items = [("h-apps.svg", "01", "SHIPPED", "Apps on the stores", "Built end to end in Flutter"),
             ("h-shopify.svg", "02", "COMMERCE", "Shopify apps & themes", "Tools that help merchants sell more"),
             ("h-stack.svg", "03", "TOOLKIT", "What I build with", "The stack I reach for every day"),
             ("h-activity.svg", "04", "ACTIVITY", "Contribution graph", "Eaten daily by a very hungry snake")]
    W, H = 600, 170
    for fname, num, kicker, title, sub in items:
        b = f'<text x="2" y="34" class="m" font-size="20" fill="{CYAN}" letter-spacing="3">{num} / {kicker}</text>'
        b += f'<text x="0" y="98" class="s" font-size="50" font-weight="800" letter-spacing="-1.5" fill="{TEXT}">{e(title)}</text>'
        b += f'<text x="2" y="142" class="s" font-size="24" fill="{MUTED}">{e(sub)}</text>'
        mwrite(fname, svg_doc(W, H, b, title))


def m_app_cards():
    W, H = 400, 460
    for slug, name, cat, ic, summary, stores, tone in APPS:
        d = img_data(os.path.join(PUB, "store-assets", ic))
        extra = ('<clipPath id="ic"><rect width="130" height="130" rx="34"/></clipPath>'
                 f'<radialGradient id="tone" cx="1" cy="0" r="1.1"><stop offset="0" stop-color="{tone}" stop-opacity=".32"/>'
                 f'<stop offset="1" stop-color="{tone}" stop-opacity="0"/></radialGradient>')
        b = frame(W, H, 32)
        b += f'<rect width="{W}" height="{H}" fill="url(#tone)"/><rect width="{W}" height="5" fill="{tone}"/>'
        b += f'<g transform="translate(32 40)"><g clip-path="url(#ic)"><image href="{d}" width="130" height="130"/></g></g>'
        b += f'<circle cx="{W-56}" cy="72" r="28" fill="#fff" fill-opacity=".07" stroke="#fff" stroke-opacity=".16"/>'
        b += f'<path d="M{W-64} 80 l16 -16 M{W-60} 64 h12 v12" stroke="{TEXT}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        lines = wrap(name, 13)[:2]
        y = 232
        for line in lines:
            b += f'<text x="32" y="{y}" class="s" font-size="38" font-weight="800" letter-spacing="-1" fill="{TEXT}">{e(line)}</text>'
            y += 44
        b += f'<text x="32" y="{y + 4}" class="m" font-size="18" fill="{tone}">{e(cat.split(" · ")[0].upper())}</text>'
        x = 32
        for st in stores:
            ic2 = "googleplay" if st == "Google Play" else "apple"
            label = "Play" if st == "Google Play" else "iOS"
            w = 140
            b += f'<rect x="{x}" y="380" width="{w}" height="50" rx="25" fill="#fff" fill-opacity=".08" stroke="#fff" stroke-opacity=".18"/>'
            b += icon(ic2, x + 22, 393, 24, "#FFFFFF")
            b += f'<text x="{x+56}" y="413" class="s" font-size="21" font-weight="700" fill="{TEXT}">{label}</text>'
            x += w + 14
        b += frame_end(W, H, 32)
        mwrite(f"app-{slug}.svg", svg_doc(W, H, b, f"{name}: {summary}", extra))

    b = frame(W, H, 32)
    b += (f'<radialGradient id="x" cx="0" cy="1" r="1.1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".4"/>'
          f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" fill="url(#x)"/>')
    b += f'<circle cx="98" cy="106" r="58" fill="#fff" fill-opacity=".05" stroke="url(#acc)" stroke-width="3"/>'
    b += f'<path d="M80 124 l36 -36 M88 88 h28 v28" stroke="{TEXT}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
    for i, (t, f) in enumerate([("See every", TEXT), ("app with", TEXT), ("screenshots", "url(#acc)")]):
        b += f'<text x="32" y="{240 + i*46}" class="s" font-size="40" font-weight="800" letter-spacing="-1" fill="{f}">{t}</text>'
    b += f'<text x="32" y="414" class="s" font-size="20" fill="{MUTED}">Portfolio →</text>'
    b += frame_end(W, H, 32)
    mwrite("app-all.svg", svg_doc(W, H, b, "See all apps on my portfolio"))


def m_shopify():
    W, H = 600, 880
    shot = img_data(os.path.join(PUB, "packly-store.jpg"), 1000)
    pk = img_data(os.path.join(PUB, "store-assets", "shopify-packly-2-icon.jpg"))
    defs = ('<clipPath id="shot"><rect width="540" height="250" rx="22"/></clipPath><clipPath id="pki"><rect width="72" height="72" rx="20"/></clipPath>'
            f'<radialGradient id="gg" cx="0" cy="1" r="1"><stop offset="0" stop-color="{GREEN}" stop-opacity=".3"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>')
    b = frame(W, H, 32) + f'<rect width="{W}" height="{H}" fill="url(#gg)"/>'
    b += f'<g transform="translate(30 30)"><g clip-path="url(#shot)"><image href="{shot}" width="540" height="250" preserveAspectRatio="xMidYMid slice"/></g></g>'
    b += f'<g transform="translate(30 316)"><g clip-path="url(#pki)"><image href="{pk}" width="72" height="72"/></g></g>'
    b += f'<text x="122" y="356" class="s" font-size="40" font-weight="800" letter-spacing="-1" fill="{TEXT}">Packly</text>'
    b += f'<text x="123" y="386" class="m" font-size="18" fill="{GREEN}">SHOPIFY APP · BUNDLES</text>'
    desc = "A bundle and pack builder for Shopify. Merchants set up fixed multipacks or let shoppers build their own pack, and average order value goes up."
    for i, line in enumerate(wrap(desc, 42)):
        b += f'<text x="30" y="{450 + i*34}" class="s" font-size="24" fill="{MUTED}">{e(line)}</text>'
    y = 450 + len(wrap(desc, 42)) * 34 + 20
    for f in ["Fixed multipacks", "Build-your-own packs", "Theme app blocks"]:
        w = 36 + len(f) * 11.5
        b += f'<rect x="30" y="{y}" width="{w:.0f}" height="46" rx="23" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".4"/>'
        b += f'<text x="48" y="{y+30}" class="s" font-size="20" font-weight="600" fill="{GREEN}">{f}</text>'
        y += 58
    b += f'<text x="30" y="{y+40}" class="s" font-size="22" font-weight="600" fill="{TEXT}">View the app page →</text>'
    H = y + 80
    b = b.replace(f'height="{880}"', f'height="{H}"')
    b += frame_end(W, H, 32)
    mwrite("shop-packly.svg", svg_doc(W, H, b, "Packly, a Shopify bundle and multipack builder", defs))

    W2 = 600
    b = frame(W2, 1000, 32)
    b += (f'<radialGradient id="ag" cx="1" cy="1" r="1"><stop offset="0" stop-color="{AMBER}" stop-opacity=".24"/>'
          f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient><rect width="{W2}" height="1000" fill="url(#ag)"/>')
    b += f'<rect x="30" y="34" width="72" height="72" rx="20" fill="{AMBER}" fill-opacity=".14" stroke="{AMBER}" stroke-opacity=".45"/>'
    b += f'<text x="66" y="84" text-anchor="middle" font-family="Georgia,serif" font-size="40" font-style="italic" fill="{AMBER}">A</text>'
    b += f'<text x="122" y="74" class="s" font-size="40" font-weight="800" letter-spacing="-1" fill="{TEXT}">Aurelien</text>'
    b += f'<text x="123" y="104" class="m" font-size="18" fill="{AMBER}">SHOPIFY THEME · GUIDE</text>'
    desc = "A premium storefront theme, with public setup docs and a support form for merchants."
    lines = wrap(desc, 42)
    for i, line in enumerate(lines):
        b += f'<text x="30" y="{170 + i*34}" class="s" font-size="24" fill="{MUTED}">{e(line)}</text>'
    y = 170 + len(lines) * 34 + 30
    b += f'<text x="30" y="{y}" class="s" font-size="22" font-weight="600" fill="{TEXT}">Read the guide →</text>'
    H2 = y + 40
    b = b.replace('height="1000"', f'height="{H2}"')
    b += frame_end(W2, H2, 32)
    mwrite("shop-aurelien.svg", svg_doc(W2, H2, b, "Aurelien Shopify theme guide"))


def m_stack():
    cols = [("Mobile", CYAN, [("flutter", "Flutter"), ("dart", "Dart"), ("firebase", "Firebase"),
                              ("androidstudio", "Android"), ("swift", "Swift"), ("kotlin", "Kotlin")]),
            ("Commerce", GREEN, [("shopify", "Shopify"), ("_liquid", "Liquid"), ("_polaris", "Polaris"),
                                 ("graphql", "GraphQL"), ("_remix", "App Bridge"), ("figma", "Figma")]),
            ("Web & tools", VIOLET, [("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"),
                                     ("nodedotjs", "Node.js"), ("tailwindcss", "Tailwind"), ("git", "Git")])]
    W = 600
    box_h = 72 + 2 * 140 + 10
    H = 30 + len(cols) * (box_h + 20) + 10
    b = frame(W, H, 32)
    for ci, (title, color, items) in enumerate(cols):
        y0 = 30 + ci * (box_h + 20)
        b += f'<rect x="24" y="{y0}" width="552" height="{box_h}" rx="24" fill="#fff" fill-opacity=".025" stroke="#fff" stroke-opacity=".07"/>'
        b += f'<circle cx="52" cy="{y0+38}" r="7" fill="{color}"/><text x="70" y="{y0+46}" class="s" font-size="26" font-weight="700" fill="{TEXT}">{e(title)}</text>'
        for i, (ic, label) in enumerate(items):
            r, c = divmod(i, 3)
            tx, ty = 40 + c * 176, y0 + 72 + r * 140
            b += f'<rect x="{tx}" y="{ty}" width="164" height="128" rx="20" fill="{CARD2}" stroke="#fff" stroke-opacity=".08"/>'
            cx = tx + 82
            if ic.startswith("_"):
                glyph = {"_liquid": "{%", "_polaris": "P", "_remix": "AB"}[ic]
                b += f'<text x="{cx}" y="{ty+66}" text-anchor="middle" class="m" font-size="36" font-weight="700" fill="{GREEN}">{e(glyph)}</text>'
            else:
                b += icon(ic, cx - 24, ty + 22, 48)
            b += f'<text x="{cx}" y="{ty+106}" text-anchor="middle" class="s" font-size="21" fill="{MUTED}">{e(label)}</text>'
    b += frame_end(W, H, 32)
    mwrite("stack.svg", svg_doc(W, H, b, "Tech stack"))


def m_cta():
    W, H = 600, 470
    defs = (f'<radialGradient id="c1" cx=".1" cy=".1" r=".9"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="c2" cx=".9" cy="1" r=".9"><stop offset="0" stop-color="{GREEN}" stop-opacity=".3"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>')
    b = f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="32"/></clipPath><g clip-path="url(#clip)">'
    b += f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#c1)"/><rect width="{W}" height="{H}" fill="url(#c2)"/><rect width="{W}" height="{H}" fill="url(#dots)"/>'
    b += f'<text x="300" y="70" text-anchor="middle" class="m" font-size="19" fill="{CYAN}" letter-spacing="3">LET\'S BUILD SOMETHING</text>'
    for i, t in enumerate(["Got an app or a", "Shopify store", "in mind?"]):
        b += f'<text x="300" y="{136 + i*58}" text-anchor="middle" class="s" font-size="52" font-weight="800" letter-spacing="-1.5" fill="{TEXT}">{t}</text>'
    b += f'<text x="300" y="320" text-anchor="middle" class="s" font-size="23" fill="{MUTED}">I reply fastest on WhatsApp.</text>'
    b += f'<rect x="120" y="356" width="360" height="72" rx="36" fill="{BRAND["whatsapp"]}"/>'
    b += icon("whatsapp", 160, 376, 32, "#06210F")
    b += f'<text x="206" y="402" class="s" font-size="25" font-weight="700" fill="#06210F">Chat on WhatsApp</text>'
    b += f'</g><rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="32" fill="none" stroke="url(#edge)" stroke-width="1.5"/>'
    mwrite("cta.svg", svg_doc(W, H, b, "Got an app or a Shopify store in mind? Chat on WhatsApp", defs))


hero(); buttons(); headers(); app_cards(); shopify(); stack(); cta()
m_hero(); m_buttons(); m_headers(); m_app_cards(); m_shopify(); m_stack(); m_cta()
