"""Bygger data/events.json for Skjer i Ålesund.

Henter Ålesund-arrangementer og billettpriser fra Tikkio og programmet til
Parken kulturhus, slår sammen gjentatte forestillinger, og legger til
manuelle arrangementer fra data/manual.json. Overstyringer (kategori, tittel,
tid, notat) ligger i data/overrides.json, med normalisert tittel som nøkkel
(eller «parken-<id>» for et bestemt Parken-arrangement).

Kjør: python3 scripts/sync.py
"""
import datetime
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TZ = ZoneInfo("Europe/Oslo")
LISTING = "https://tikkio.com/locations/151197-alesund"
PARKEN = "https://www.parkenkulturhus.no"
PARKEN_VENUE = "Parken kulturhus"
PARKEN_ADDRESS = "Parkgata 3B, 6003 Ålesund"
# (terminliste, lag, pause til): et lag med en dato hentes ikke før den datoen (sesongpause, ingen varsel om tom liste).
AAFK_TEAMS = [("https://www.aafk.no/terminliste", "Aalesund", None),
              ("https://www.aafk.no/lag/aalesund-fk-kvinner-senior-a/terminliste", "AaFK Kvinner",
               datetime.date(2027, 2, 1))]  # sesongen 2026 er ferdig (siste hjemmekamp 7. nov)
AAFK_VENUE = "Color Line Stadion"
DAMP = "https://www.dampsentralen.no"
DAMP_VENUE = "Dampsentralen"
OCONNORS = "https://oconnors.no/alesund"
OCONNORS_VENUE = "O'Connor's"
OCONNORS_ADDRESS = "Brunholmgata 10, 6004 Ålesund"
LIVRORE = "https://livrore.no"
LIVRORE_VENUE = "Liv & Røre Moa"
LIVRORE_ADDRESS = "Langelandsvegen 35, 6010 Ålesund"
FABRIKKEN = "https://www.fabrikkenkulturscene.no"
FABRIKKEN_VENUE = "Fabrikken Kulturscene"
FORUM = "https://forumaalesund.no"
FORUM_VENUE = "Forum Ålesund"
FORUM_ADDRESS = "Kongensgate 24, 6002 Ålesund"
VINOBAR = "https://vinobar.no"
VINOBAR_VENUE = "Vino Bar"
VINOBAR_ADDRESS = "Apotekergata 10, 6004 Ålesund"
SOBRA = "https://www.sobrascene.no"
SOBRA_VENUE = "Sobra Scene"
SOBRA_ADDRESS = "Korsegata 6, 6002 Ålesund"
DEVOLD = "https://devoldfabrikken.no"
DEVOLD_VENUE = "Devoldfabrikken"
DEVOLD_ADDRESS = "Geilneset 16, 6030 Langevåg"
VITI = "https://www.vitimusea.no"
# Viti har museer i flere kommuner. Bare de i Ålesund er med: (navn hos Viti) -> (navn på siden, adresse)
VITI_MUSEUMS = {"Jugendstilsenteret og KUBE": ("Jugendstilsenteret og KUBE", "Apotekergata 16, Ålesund"),
                "Sunnmøre museum": ("Sunnmøre museum", "Museumsvegen 12, 6015 Ålesund")}
MONTHS = ["jan", "feb", "mar", "apr", "mai", "jun", "jul", "aug", "sep", "okt", "nov", "des"]
UA = {"User-Agent": "Mozilla/5.0 (skjer-i-alesund; +https://github.com)", "Accept-Language": "nb-NO,nb;q=0.9"}

ALESUND_VENUES = ("Løvenvold", "Terminalen", "Venterommet")
VENUE_NAMES = {"Terminalen": "Terminalen Byscene", "Spjelkavik kyrkje": "Spjelkavik kirke"}
# Samme sted skrevet ulikt i ulike kilder. Slås sammen helt til slutt (uansett store/små bokstaver), etter at id-ene
# er laget, så arrangementssidene beholder adressen. Venstre side: skrivemåte i små bokstaver; høyre: navnet som vises.
SAME_VENUE = {
    "fabrikken kulturscene": "Fabrikken Kulturscene",
    "spjelkavik kyrkje": "Spjelkavik kirke", "spjelkavik kirke": "Spjelkavik kirke",
    "langevåg kirke": "Langevåg kyrkje", "langevåg kyrkje": "Langevåg kyrkje",
    "borgund kirke": "Borgund kirke", "borgund kyrkje": "Borgund kirke",
}
# Kurs, medlemskap og ungdomsforestillinger som ikke hører hjemme i kalenderen
SKIP = re.compile(r"medlemsskap|gruppe, høst|day pass|cowork|festivalpass|SPIRE(?!fest)|foredrag|påmelding|^FUND$|^test ?arrangement$|^årskort\b", re.I)
# Steder rundt Ålesund: Tikkio-arrangementer som siles bort, men nevner et av dem eller mangler sted, gir varsel
NEAR_ALESUND = re.compile(r"Ålesund|Aalesund|Spjelkavik|Moa\b|Borgund|Vigra|Giske|Hessa|Valderøy|Ellingsøy|Nørvasundet|Volsdalen", re.I)
# Nabosteder eieren vil ha med fast: Tikkio-arrangementer her tas med automatisk, med stedet i notatet
NEAR_TOWNS = re.compile(r"\b(Langevåg|Eidsnes|Fiskarstrand|Mauseidvåg|Solavågen|Skodje|Tennfjord|Vatne|Ørskog|Sjøholt|"
                        r"Giske|Valderøya?|Vigra|Roald|Godøya?|Alnes|Ellingsøya?|Spjelkavik)\b", re.I)
SULA = ("langevåg", "eidsnes", "fiskarstrand", "mauseidvåg", "solavågen")
GISKE = ("giske", "valderøy", "valderøya", "vigra", "roald", "godøy", "godøya", "alnes")
UNSURE = []  # (url, tekst) fra siste fetch_tikkio()
PARKEN_FAILED = set()  # Parken-sider som ikke svarte i siste fetch_parken()
# Konserter Parken selger billetter til, men som holdes et annet sted («Hvor:» på siden). Kirker kjennes igjen på navnet
PARKEN_OTHER = {"sobra scene": (SOBRA_VENUE, SOBRA_ADDRESS), "forum galleri": (FORUM_VENUE, FORUM_ADDRESS),
                "gomerhuset": ("Gomerhuset", "Skodje"), "ålesund kirke": ("Ålesund kirke", "Kirkegata 2, 6004 Ålesund")}
# Billettyper som ikke er reelle priser
NOISE = re.compile(r"ledsager|rullestol|gjest|faktura|flyttet|uttak|copy|gratisbillett", re.I)
REGULAR = re.compile(r"ordin|^billett$|^standard|^voksen|^kinobillett|^parkett", re.I)
MONTHS = ["jan", "feb", "mar", "apr", "mai", "jun", "jul", "aug", "sep", "okt", "nov", "des"]


def get(url):
    """Henter en side. Svarer ikke siden (tidsavbrudd, brutt forbindelse, 5xx), prøves den én gang til
    etter 5 sekunder før feilen går videre og blir varsel. 4xx (404, 429 osv.) prøves ikke på nytt her."""
    req = urllib.request.Request(url, headers=UA)
    for attempt in (1, 2):
        try:
            return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if attempt == 2 or e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == 2:
                raise
        print(f"Prøver igjen: {url}", file=sys.stderr)
        time.sleep(5)


def slug(text):
    t = unicodedata.normalize("NFKD", text.lower().replace("ø", "o").replace("æ", "ae").replace("å", "a"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60]


def clean_title(name):
    t = html.unescape(name).strip()
    t = re.sub(r"^(ekstrashow!|ekstrakonsert!|få bill!|utsolgt!)\s*", "", t, flags=re.I)
    t = re.sub(r"\s*//.*$", "", t)                      # « // Terminalen Byscene»
    t = re.sub(r"\s*/\s*\d{1,2}\.\d{1,2}\s*$", "", t)   # « / 5.11»
    t = re.sub(r"\s*\|\s*Support:.*$", "", t, flags=re.I)
    return t.strip(" |-")


def norm_key(title):
    return slug(re.sub(r"\b(premiere|gr\.\s*\d)\b", "", title, flags=re.I))


def clean_address(street, venue):
    # Tikkio har iblant bare stedsnavnet i adressefeltet; uten husnummer er det ikke en adresse
    a = re.sub(r",\s*(Norge|Norway)\s*$", "", (street or "").strip())
    return a if re.search(r"\d", a) and a != venue else ""


def fetch_tikkio():
    page = get(LISTING)
    spelling = {}  # Tikkio staver samme sted ulikt («kyrkje»/«Kyrkje»); første skrivemåte vinner
    today = datetime.datetime.now(TZ).date()
    raw = []
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', page, re.S):
        items = json.loads(m.group(1)).get("itemListElement")
        if not items:
            continue
        for it in (items.values() if isinstance(items, dict) else items):
            it = it.get("item", it)
            loc = it.get("location") or {}
            addr = loc.get("address") if isinstance(loc.get("address"), dict) else {}
            venue = (loc.get("name") or "").strip()
            city = (addr.get("addressLocality") or "").strip()
            # Bynavnet mangler av og til (Dampsentralen), men gateadressen sier «6003 Ålesund»
            in_alesund = city == "Ålesund" or "Ålesund" in (addr.get("streetAddress") or "")
            name = html.unescape(it.get("name") or "").strip()
            start = datetime.datetime.fromisoformat(it["startDate"]).astimezone(TZ)
            offer = it.get("offers") or {}
            offer = offer[0] if isinstance(offer, list) else offer
            url = offer.get("url") or ""
            near = None
            if not (in_alesund or any(v in venue for v in ALESUND_VENUES)):
                near = NEAR_TOWNS.search(" ".join([city, addr.get("streetAddress") or "", venue]))
            if not (in_alesund or near or any(v in venue for v in ALESUND_VENUES)):
                where = " ".join([venue, city, addr.get("streetAddress") or ""]).strip()
                if start.date() >= today and not SKIP.search(name) and (
                        NEAR_ALESUND.search(where) or not (city or addr.get("streetAddress"))):
                    UNSURE.append((url, f"{name} ({where or 'ingen sted'}, {start.date().isoformat()})"))
                continue
            if SKIP.search(name):
                continue
            if start.date() < today:
                continue
            venue = spelling.setdefault(venue.casefold(), VENUE_NAMES.get(venue, venue))
            info = tikkio_event(url, "SoldOut" in json.dumps(offer.get("availability")))
            # Oversikten har dørtiden som startDate; selve siden har «Programstart». Bruk den når dørtiden stemmer.
            prog = info.pop("prog", None)
            if prog and prog[0] == start.replace(tzinfo=None) and prog[1] > prog[0]:
                info["note"] = f"Dørene åpner {start:%H.%M}."
                start = prog[1].replace(tzinfo=TZ)
            if near:
                town = near.group(1).capitalize()
                area = " (Sula)" if town.lower() in SULA else " (Giske)" if town.lower() in GISKE and town != "Giske" else ""
                info["note"] = " ".join(x for x in (info.get("note"), f"{'På' if town.lower() in ('vigra', 'godøy', 'godøya', 'valderøy', 'valderøya', 'giske') else 'I'} {town}{area}.") if x)
            raw.append({"name": name, "venue": venue, "start": start,
                        "address": clean_address(addr.get("streetAddress"), venue),
                        "url": url, **info})
    return raw


def tikkio_event(url, sold=False):
    """Billettypene og statusen fra én Tikkio-side. Oversikten sier alltid «InStock»; bare merket på
    selve siden («Utsolgt» / «Få billetter igjen», over bildet) sier om det er utsolgt eller nesten."""
    page = ""
    if url:
        try:
            page = get(url)
            time.sleep(0.5)
        except Exception as e:  # en enkelt side som feiler skal ikke stoppe hele kjøringen
            print("feil:", url, e, file=sys.stderr)
    badge = re.search(r'whitespace-nowrap">\s*(Utsolgt|Få billetter igjen)\s*<', page)
    info = {"tickets": tikkio_tickets(page), "soldOut": sold or bool(badge and badge.group(1) == "Utsolgt"),
            "few": bool(badge and badge.group(1) == "Få billetter igjen")}
    prog = tikkio_programstart(page)
    if prog:
        info["prog"] = prog
    return info


def tikkio_programstart(page):
    """(dørtid, programstart) fra «Dørene åpner 14.12.2026 17:30 … Programstart 19:00» på en Tikkio-side, eller None.
    Programstart har ikke dato; den regnes til samme dag som dørene (eller dagen etter hvis den er før dørtiden)."""
    m = re.search(r"Dørene åpner\s+(\d{2})\.(\d{2})\.(\d{4})\s+(\d{1,2}):(\d{2})\s+(?:Slutt\s+[\d.]+\s+[\d:]+\s+)?"
                  r"Programstart\s+(\d{1,2}):(\d{2})", page_text(page).replace("\n", " "))
    if not m:
        return None
    d, mo, y, h, mi, ph, pm = (int(x) for x in m.groups())
    try:
        doors = datetime.datetime(y, mo, d, h, mi)
        prog = doors.replace(hour=ph, minute=pm)
    except ValueError:
        return None
    if prog < doors:
        prog += datetime.timedelta(days=1)
    return doors, prog


def tikkio_tickets(page):
    tickets = []
    pat = r'"item_name":"((?:[^"\\]|\\.)*)","item_brand":"[^"]*","item_category":\d+,"affiliation":"(?:[^"\\]|\\.)*","price":"([\d.]+)"'
    for t in re.finditer(pat, page):
        pair = (json.loads('"' + t.group(1) + '"').strip(" /|"), float(t.group(2)))
        if pair not in tickets:
            tickets.append(pair)
    return tickets


def page_text(page):
    """HTML til ren tekst med én linje per element, så regexene ikke avhenger av markup."""
    page = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", page, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", "\n", page)).replace("\xa0", " ")
    return "\n".join(line for line in (re.sub(r"\s+", " ", l).strip() for l in text.split("\n")) if line)


def guess_year(day, month, today):
    # Datoer uten år («07.11»): velg neste gang datoen kommer, med litt slakk bakover
    year = today.year
    if datetime.date(year, month, day) < today - datetime.timedelta(days=60):
        year += 1
    return year


def parse_parken(page, today):
    """Leser ett arrangement fra Parken. Returnerer (tittel, [(start, status)], pris-tuple), der status er
    «sold», «few» («Få billetter igjen») eller tom."""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
    title = clean_title(re.sub(r"<[^>]+>", " ", h1.group(1))) if h1 else ""
    title = re.sub(r"\s+", " ", title).strip()
    text = page_text(page)
    # Hovedinnholdet kommer først; kutt før «andre arrangementer» så vi ikke leser naboene
    text = re.split(r"\n(?:Se også|Andre arrangementer|Du vil kanskje også like|Relaterte arrangementer)\n", text)[0]

    shows = []
    status = {"Utsolgt": "sold", "Få billetter igjen": "few"}
    # Tidspunktlista har ikke år («19.11 - kl. 18:30»). Event-JSON-LD har neste forestilling med år; bruk den som
    # anker når gjetningen havner langt før den, ellers blir et arrangement neste høst gjettet til i år (Klypa 19.–20. nov. 2027 ble 2026).
    first = re.search(r'"@type":\s*"Event".{0,400}?"startDate":\s*"(\d{4})-(\d{2})-(\d{2})', page, re.S)
    first = datetime.date(*(int(x) for x in first.groups())) if first else None
    for m in re.finditer(r"\b(\d{1,2})\.(\d{1,2})\s*-\s*kl\.\s*(\d{1,2})[:.](\d{2})(?:\s*-\s*\d{1,2}[:.]\d{2})?\s*(Utsolgt|Få billetter igjen)?", text):
        d, mo, hh, mm = (int(x) for x in m.group(1, 2, 3, 4))
        try:
            year = guess_year(d, mo, today)
            if first and datetime.date(year, mo, d) < first - datetime.timedelta(days=60):
                year = first.year + (datetime.date(first.year, mo, d) < first - datetime.timedelta(days=60))
            start = datetime.datetime(year, mo, d, hh, mm, tzinfo=TZ)
        except ValueError:
            continue
        if all(s != start for s, _ in shows):
            shows.append((start, status.get(m.group(5), "")))
    if not shows:
        m = re.search(r"\b(\d{1,2})\.\s*(" + "|".join(MONTHS) + r")[a-zæøå]*\.?\s*(\d{4})(?:\s*kl\.\s*(\d{1,2})[:.](\d{2}))?", text, re.I)
        if m:
            d, mo, y = int(m.group(1)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(3))
            hh, mm = (int(m.group(4)), int(m.group(5))) if m.group(4) else (0, 0)
            try:
                start = datetime.datetime(y, mo, d, hh, mm, tzinfo=TZ)
                shows.append((start, ""))
            except ValueError:
                pass
    # Merket over bildet gjelder hele arrangementet; bruk det når det bare er én forestilling uten egen status
    hero = re.search(r'class="sale-status sale-status-\d">\s*<p>\s*([^<]*?)\s*</p>', page)
    if len(shows) == 1 and not shows[0][1] and hero:
        shows[0] = (shows[0][0], status.get(hero.group(1), ""))

    price = None
    m = re.search(r"Pris:\s*(?:\n\s*)?(?:fra\s*)?(\d[\d .]*?)\s*kr(?:\s*til\s*(\d[\d .]*?)\s*kr)?", text, re.I)
    if m:
        lo = int(re.sub(r"\D", "", m.group(1)))
        hi = int(re.sub(r"\D", "", m.group(2))) if m.group(2) else None
        price = (f"{lo}–{hi} kr" if hi and hi != lo else f"{lo} kr", lo, "")
    elif re.search(r"Pris:\s*(?:\n\s*)?Gratis", text, re.I):
        price = ("Gratis", 0, "")
    return title, shows, price


def parken_place(page):
    """(sted, adresse) når «Hvor:» på Parken-siden er et sted utenfor huset (kirke, Sobra, Gomerhuset …), ellers None."""
    m = re.search(r"\bHvor:\s*([^\n]+)", page_text(page))
    where = m.group(1).strip() if m else ""
    if where.lower() in PARKEN_OTHER:
        return PARKEN_OTHER[where.lower()]
    return (where, "") if re.search(r"\b\w*(?:kirke|kyrkje|kapell)\b", where, re.I) else None


def fetch_parken():
    try:
        listing = get(PARKEN + "/program/")
    except Exception as e:
        print("Parken: klarte ikke å hente programmet:", e, file=sys.stderr)
        return []
    today = datetime.datetime.now(TZ).date()
    urls = []
    for m in re.finditer(r'href="((?:https://www\.parkenkulturhus\.no)?/program/(\d+)-[^"/?#]+/?)"', listing):
        url = m.group(1) if m.group(1).startswith("http") else PARKEN + m.group(1)
        if all(u != url for u, _ in urls):
            urls.append((url, m.group(2)))
    raw = []
    PARKEN_FAILED.clear()
    for url, pid in urls:
        page = None
        # Parken svarer «429 Too Many Requests» når vi henter mange sider fort; vent og prøv igjen
        for wait in (0, 10, 30):
            if wait:
                time.sleep(wait)
            try:
                page = get(url)
                break
            except urllib.error.HTTPError as e:
                err = e
                if e.code != 429 and e.code < 500:
                    break
                ra = e.headers.get("Retry-After", "")
                if ra.isdigit():
                    time.sleep(min(int(ra), 60))
            except Exception as e:
                err = e
        time.sleep(1)
        if page is None:  # en enkelt side som feiler skal ikke stoppe hele kjøringen
            print("feil:", url, err, file=sys.stderr)
            PARKEN_FAILED.add(url)
            continue
        title, shows, price = parse_parken(page, today)
        genre = parken_genre(page)
        place = parken_place(page)
        if not title or not shows or SKIP.search(title):
            continue
        for start, st in shows:
            if start.date() < today:
                continue
            raw.append({"name": title, "venue": PARKEN_VENUE, "address": PARKEN_ADDRESS, "start": start, "url": url,
                        "tickets": [], "price": price, "soldOut": st == "sold", "few": st == "few", "src": "parken", "genre": genre, "group": "parken-" + pid,
                        **({"at": place} if place else {}),
                        "noTime": start.hour == 0 and start.minute == 0})  # dato uten klokkeslett
    print(f"Parken: {len(urls)} lenker, {len(raw)} forestillinger", file=sys.stderr)
    return raw


def fetch_dampsentralen():
    """Kalenderen til Dampsentralen (Squarespace; ?format=json gir kommende arrangementer). Når beskrivelsen lenker til et
    Tikkio-arrangement, hentes billettprisene derfra. Ellers vises «Pris hos arrangør». Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        data = json.loads(get(DAMP + "/kalender?format=json"))
    except Exception as e:
        warn(f"Klarte ikke å hente kalenderen til Dampsentralen: {e}")
        return None
    items = data.get("upcoming")
    if not isinstance(items, list):
        warn("Fant ikke «upcoming» i kalenderen til Dampsentralen. Sjekk om dampsentralen.no har endret siden.")
        return None
    raw = []
    for it in items:
        if not it.get("startDate") or not it.get("title"):
            continue
        start = datetime.datetime.fromtimestamp(it["startDate"] / 1000, TZ).replace(second=0, microsecond=0)
        if start.date() < today:
            continue
        name = re.sub(r"^[^\wÆØÅæøå]+|[^\wÆØÅæøå.!?]+$", "", html.unescape(it["title"]).strip())
        text = (it.get("excerpt") or "") + (it.get("body") or "")
        ticket = re.search(r'https://tikkio\.com/events/\d+[^"\'<\s]*', text)
        url = ticket.group(0) if ticket else DAMP + (it.get("fullUrl") or "/kalender")
        raw.append({"name": name, "venue": DAMP_VENUE, "start": start, "address": "", "url": url,
                    **(tikkio_event(url) if ticket else {"tickets": [], "soldOut": False})})
    print(f"Dampsentralen: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def fetch_oconnors():
    """Programmet til O'Connor's Irish Pub (oconnors.no/alesund/hva-skjer/). Hvert arrangement har en egen side med dato, tid og pris.
    Sportsvisninger er ikke egne arrangementer hos dem og er ikke med. Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        listing = get(OCONNORS + "/hva-skjer/")
    except Exception as e:
        warn(f"Klarte ikke å hente programmet til O'Connor's: {e}")
        return None
    links = list(dict.fromkeys(re.findall(r'href="(https://oconnors\.no/alesund/event/[^"]+)"', listing)))
    if not links and "resthon-events-query" not in listing:
        warn("Fant ikke arrangementlista hos O'Connor's. Sjekk om oconnors.no har endret siden.")
        return None
    raw = []
    for url in links:
        try:
            page = get(url)
            time.sleep(0.5)
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
            continue
        text = lambda label: (m.group(1).strip() if (m := re.search(rf'<p class="label">{label}</p>\s*<p class="value">([^<]*)</p>', page)) else "")
        name = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
        day = re.search(r"(\d{1,2})\.\s*([a-zæøå]{3})", text("Dato").lower())
        hm = re.search(r"(\d{1,2}):(\d{2})", html.unescape(text("Tid")))
        if not (name and day and day.group(2) in MONTHS):
            print("Hopper over arrangement hos O'Connor's (uventet side):", url, file=sys.stderr)
            continue
        month = MONTHS.index(day.group(2)) + 1
        year = today.year + (1 if month < today.month - 1 else 0)
        start = datetime.datetime(year, month, int(day.group(1)), int(hm.group(1)) if hm else 0, int(hm.group(2)) if hm else 0, tzinfo=TZ)
        if start.date() < today:
            continue
        price = re.search(r"(\d+)", text("Pris"))
        body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(page)))
        title = re.sub(r"<[^>]+>", "", html.unescape(name.group(1))).strip().replace("’", "'")
        title = re.sub(r"\s+(hos\s+)?O'Connor's( Ålesund)?\s*$", "", title).strip(" !") or title  # stedet står allerede ved siden av
        raw.append({"name": title, "venue": OCONNORS_VENUE, "address": OCONNORS_ADDRESS,
                    "start": start, "url": url, "tickets": [], "soldOut": False, "noTime": not hm,
                    "group": "oconnors-" + start.date().isoformat() + "-" + slug(name.group(1))[:30],  # hver kveld har egen side og egen lenke
                    "price": (f"{price.group(1)} kr", int(price.group(1)), "") if price else None,
                    "gratis": bool(re.search(r"gratis å være med", listing, re.I))})
    print(f"O'Connor's: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def fetch_livrore():
    """Liv & Røre på Amfi Moa (livrore.no, samme Thon-løsning som O'Connor's). Arrangementslista kommer fra WordPress-API-et
    (resthon_event); dato, tid og pris står på hver arrangementsside. DJ-planen for helgene (en tekstliste på
    /dj-hver-helg-pa-liv-rore/) blir ett samlekort. Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        items = json.loads(get(LIVRORE + "/wp-json/wp/v2/resthon_event?per_page=100"))
    except Exception as e:
        warn(f"Klarte ikke å hente arrangementene til Liv & Røre: {e}")
        return None
    if not isinstance(items, list):
        warn("Fant ikke arrangementlista hos Liv & Røre. Sjekk om livrore.no har endret siden.")
        return None
    raw = []
    for it in items:
        url = it.get("link") or ""
        try:
            page = get(url)
            time.sleep(0.5)
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
            continue
        text = lambda label: (html.unescape(m.group(1)).strip() if (m := re.search(rf'<p class="label">{label}</p>\s*<p class="value">([^<]*)</p>', page)) else "")
        day = re.search(r"(\d{1,2})\.\s*([a-zæøå]{3})", text("Dato").lower())
        hm = re.search(r"(\d{1,2}):(\d{2})", text("Tid"))
        if not (day and day.group(2) in MONTHS):
            print("Hopper over arrangement hos Liv & Røre (uventet side):", url, file=sys.stderr)
            continue
        month = MONTHS.index(day.group(2)) + 1
        year = today.year + (1 if month < today.month - 1 else 0)
        start = datetime.datetime(year, month, int(day.group(1)), int(hm.group(1)) if hm else 0, int(hm.group(2)) if hm else 0, tzinfo=TZ)
        if start.date() < today:
            continue
        title = html.unescape(it["title"]["rendered"]).strip()
        title = re.sub(r"\s+(på|hos)\s+Liv\s*(&|og)\s*Røre(\s*(–|-)?\s*Moa)?\b", "", title)
        title = re.sub(r"[^\w.!?)]+$", "", title).strip() or title  # emojier til slutt
        pris = text("Pris")
        price = re.search(r"(\d+)", pris)
        price = (f"{price.group(1)} kr", int(price.group(1)), "") if price else ("Gratis", 0, "") if re.search(r"free|gratis", pris, re.I) else None
        notes = []
        if (age := re.search(r"(\d{2})\+", text("Alder"))):
            notes.append(f"Aldersgrense {age.group(1)} år.")
        # Fritekstenen sier iblant et annet klokkeslett enn feltet «Tid»; da er det usikkert hva som gjelder
        body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(it.get("content", {}).get("rendered", ""))))
        other = re.search(r"Tid:\s*(\d{1,2})[:.](\d{2})", body)
        uncertain = bool(hm and other and (int(other.group(1)), other.group(2)) != (int(hm.group(1)), hm.group(2)))
        if uncertain:
            notes.append(f"Arrangementssiden sier kl. {hm.group(1)}:{hm.group(2)}, men teksten under sier kl. {int(other.group(1)):02d}:{other.group(2)}. Sjekk hos Liv & Røre.")
        raw.append({"name": title, "venue": LIVRORE_VENUE, "address": LIVRORE_ADDRESS, "start": start, "url": url,
                    "tickets": [], "soldOut": False, "noTime": not hm, "price": price,
                    # Quiz har egen side per kveld (som hos O'Connor's), så hver kveld blir et eget arrangement på quiz/
                    **({"group": "livrore-" + start.date().isoformat() + "-" + slug(title)[:30]} if guess_cat(title) == "quiz" else {}),
                    "note": " ".join(notes), "uncertain": uncertain})
    # DJ hver helg: «Fredag 06.11 DJ Hamy 23:00». Kvelder som allerede har et eget klubbarrangement (f.eks. Halloween) er ikke med
    try:
        dj = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", get(LIVRORE + "/dj-hver-helg-pa-liv-rore/"))))
    except Exception as e:
        warn(f"Klarte ikke å hente DJ-planen til Liv & Røre: {e}")
        dj = ""
    own = {r["start"].date() for r in raw if guess_cat(r["name"]) == "klubb"}
    nights = []
    for d, m, who, h, mi in re.findall(r"(?:Fredag|Lørdag|Søndag|Torsdag)\s+(\d{1,2})\.(\d{1,2})\s+(DJ\s+[^\d]+?)\s+(\d{1,2})[:.](\d{2})", dj):
        month = int(m)
        year = today.year + (1 if month < today.month - 1 else 0)
        start = datetime.datetime(year, month, int(d), int(h), int(mi), tzinfo=TZ)
        if start.date() >= today and start.date() not in own:
            nights.append((start, who.strip()))
    if dj and not nights and "DJ" not in dj:
        warn("Fant ikke DJ-planen hos Liv & Røre. Sjekk om livrore.no har endret siden.")
    names = list(dict.fromkeys(re.sub(r"^DJ\s+", "", w) for _, w in nights))
    for start, who in nights:
        raw.append({"name": "DJ hver helg", "venue": LIVRORE_VENUE, "address": LIVRORE_ADDRESS, "start": start,
                    "url": LIVRORE + "/dj-hver-helg-pa-liv-rore/", "tickets": [], "soldOut": False, "cat": "klubb",
                    "price": ("", None, ""), "group": "livrore-dj", "noDates": True,
                    "note": f"Nattklubb fredag og lørdag kl. 23–03, hver helg til {fmt_day(nights[-1][0].date())}. DJ-er: "
                            + (", ".join(names[:-1]) + " og " + names[-1] if len(names) > 1 else names[0]) + "."})
    print(f"Liv & Røre: {len(raw)} arrangementer", file=sys.stderr)
    return raw


FAB_DATE = re.compile(r"\d{1,2}\.\s*(januar|februar|mars|april|mai|juni|juli|august|september|oktober|november|desember)|^(mandag|tirsdag|onsdag|torsdag|fredag|lørdag|søndag)\b", re.I)


def fabrikken_title(name):
    """«AUTUMN NIGHTS // Nordvest Big Band med solister // Lørdag 31. oktober» -> «AUTUMN NIGHTS – Nordvest Big Band med solister».
    Delene med ukedag eller dato tas bort (datoen står ved siden av), resten beholdes."""
    parts = [re.sub(r"\s+20\d\d$", "", p.strip()) for p in re.split(r"\s+/{1,2}\s+", html.unescape(name).strip())]
    return " – ".join(p for p in parts if p and not FAB_DATE.search(p)) or parts[0]


def fetch_fabrikken():
    """Programmet til Fabrikken Kulturscene (fabrikkenkulturscene.no/program, Webflow). Lista har dato, tittel og billettlenke
    (Billetto); klokkeslett (konsert-/showstart) og eventuell pris står i fritekst på arrangementsiden. Uten pris på siden
    vises «Pris hos arrangør». Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        listing = get(FABRIKKEN + "/program")
    except Exception as e:
        warn(f"Klarte ikke å hente programmet til Fabrikken Kulturscene: {e}")
        return None
    items = listing.split('role="listitem"')[1:]
    if not items:
        warn("Fant ikke arrangementlista hos Fabrikken Kulturscene. Sjekk om fabrikkenkulturscene.no har endret siden.")
        return None
    raw, parsed = [], 0
    for it in items:
        link = re.search(r'href="(/program/[^"]+)"', it)
        day = re.search(r'card-date[^>]*>\s*<div>(\d{1,2})</div><div>\.</div><div>(\d{1,2})</div><div>\.</div><div>(\d{2})</div>', it)
        name = re.search(r"<h3[^>]*>(.*?)</h3>", it, re.S)
        if not (link and day and name):
            continue
        parsed += 1
        d = datetime.date(2000 + int(day.group(3)), int(day.group(2)), int(day.group(1)))
        if d < today:
            continue
        url = FABRIKKEN + link.group(1)
        try:
            page = get(url)
            time.sleep(0.5)
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
            continue
        body = page.split("Andre arrangement")[0]
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>", "", body, flags=re.S))))
        # «konsertstart ca. 20.30», «showstart 19.00», «Julebuffet og dinnershow starter kl. 20.00», «Forestilling: 20.00»
        hm = re.search(r"(?:start|starter|forestilling)\s*:?\s*(?:ca\.?\s*|kl\.?\s*)*(\d{1,2})\s*[.:]\s*(\d{2})", text, re.I)
        doors = re.search(r"Dør\w*\s+(?:åpner|opnar)\s*:?\s*(?:kl\.?\s*)?(\d{1,2})\s*[.:]\s*(\d{2})", text, re.I)
        hm = hm or doors
        ticket = re.search(r'href="(https://billetto\.no/e/[^"]+)"', it)
        raw.append({"name": fabrikken_title(re.sub(r"<[^>]+>", "", name.group(1))), "venue": FABRIKKEN_VENUE, "address": "",
                    "start": datetime.datetime(d.year, d.month, d.day, int(hm.group(1)) if hm else 0, int(hm.group(2)) if hm else 0, tzinfo=TZ),
                    "url": ticket.group(1) if ticket else url, "tickets": [], "soldOut": False, "noTime": not hm,
                    # bare beløpet; resten av fritekstlinja er beskrivelse
                    "price": (price[0], price[1], "") if (price := viti_price(text)) else ("", None, ""),
                    "note": f"Dørene åpner {int(doors.group(1)):02d}.{doors.group(2)}." if doors and hm is not doors else ""})
    if not parsed:
        warn("Klarte ikke å lese arrangementene hos Fabrikken Kulturscene. Sjekk om fabrikkenkulturscene.no har endret siden.")
        return None
    print(f"Fabrikken Kulturscene: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def fetch_forum():
    """Programmet til Forum Ålesund (forumaalesund.no/program; galleri, liten scene og kafé i Kongensgate 24, fra folkene bak Dråpe).
    Bare det under «Nå» og «Kommer» leses. Hver arrangementsside har et schema.org-Event med dato, og feltene «Når» (klokkeslett)
    og «Inngang» (pris). Utstillinger (ExhibitionEvent) er ikke med. Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        listing = get(FORUM + "/program")
    except Exception as e:
        warn(f"Klarte ikke å hente programmet til Forum Ålesund: {e}")
        return None
    current = listing.split(">Tidligere</h2>")[0]
    slugs = list(dict.fromkeys(re.findall(r'href="/program/([^"/?#]+)"', current)))
    if ">Kommer</h2>" not in listing and ">Nå</h2>" not in listing:
        warn("Fant ikke programlista hos Forum Ålesund. Sjekk om forumaalesund.no har endret siden.")
        return None
    field = lambda page, label: (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " · ", m.group(1)))).strip(" ·")
                                 if (m := re.search(rf'<dt[^>]*>{label}</dt>\s*<dd[^>]*>(.*?)</dd>', page, re.S)) else "")
    raw, bad = [], 0
    for sl in slugs:
        url = f"{FORUM}/program/{sl}"
        try:
            try:
                page = get(url)
            except OSError:  # siden har kuttet forbindelsen av og til; prøv én gang til
                time.sleep(5)
                page = get(url)
            time.sleep(0.5)
            ld = next((d for d in (json.loads(x) for x in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S))
                       if isinstance(d, dict) and "Event" in str(d.get("@type"))), None)
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
            bad += 1
            continue
        if not ld or "Exhibition" in str(ld.get("@type")) or not ld.get("startDate"):
            continue
        first = datetime.date.fromisoformat(ld["startDate"][:10])
        last = datetime.date.fromisoformat((ld.get("endDate") or ld["startDate"])[:10])
        if (last - first).days > 3:  # lange perioder er ikke enkeltarrangementer
            continue
        when, entry = field(page, "Når"), field(page, "Inngang")
        # «kl. 19:30», «kl. 18–22»; uten tid i «Når» brukes beskrivelsen («fra kl. 18:00»)
        hm = re.search(r"kl\.?\s*(\d{1,2})(?:[:.](\d{2}))?", when) or re.search(r"kl\.?\s*(\d{1,2})[:.](\d{2})", ld.get("description", ""))
        doors = re.search(r"Dør\w*\s+(?:åpner\s+)?(?:kl\.?\s*)?(\d{1,2})[:.](\d{2})", entry, re.I)
        amount = re.match(r"(\d[\d\s]*)\s*(?:kr|,-)", entry)
        price = (f"{int(amount.group(1).replace(' ', ''))} kr", int(amount.group(1).replace(" ", "")), "") if amount \
            else ("Gratis", 0, "") if re.match(r"gratis", entry, re.I) else ("", None, "")
        kind = m.group(1).strip().lower() if (m := re.search(r'<p class="eyebrow[^"]*">([^<]+)<', page)) else ""  # «Konsert», «Verksted» …
        title = html.unescape(ld.get("name", "")).strip()
        # Forum merker det meste som «Konsert», også samtaler, verksted og kvelder som Forum Build; tittelen går foran
        other = re.search(r"verksted|talk|samtale|foredrag|workshop|build|mesterskap|konkurranse|championship", f"{kind} {title}", re.I)
        cat = "happening" if other else "konsert" if kind == "konsert" else None
        title = re.sub(r"^Konsert:\s*", "", title) or title  # kategorien står allerede på kortet
        d = first
        while d <= last:
            if d >= today:
                raw.append({"name": title, "venue": FORUM_VENUE, "address": FORUM_ADDRESS,
                            "start": datetime.datetime(d.year, d.month, d.day, int(hm.group(1)) if hm else 0, int(hm.group(2) or 0) if hm else 0, tzinfo=TZ),
                            "url": url, "tickets": [], "soldOut": False, "noTime": not hm, "group": "forum-" + sl, "price": price,
                            **({"cat": cat} if cat else {}),
                            "note": f"Dørene åpner {int(doors.group(1)):02d}.{doors.group(2)}." if doors and hm and doors.group(0) not in when else ""})
            d += datetime.timedelta(days=1)
    if slugs and bad == len(slugs):
        warn("Klarte ikke å lese noen av arrangementsidene hos Forum Ålesund. Sjekk om forumaalesund.no har endret siden.")
        return None
    print(f"Forum Ålesund: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def tikkio_organizer(url, cache):
    """Dato -> billettlenke for arrangementene på en arrangørside hos Tikkio (fra JSON-LD-lista)."""
    if url not in cache:
        cache[url] = {}
        try:
            page = get(url)
            time.sleep(0.5)
            for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', page, re.S):
                for it in json.loads(m.group(1)).get("itemListElement") or []:
                    it = it.get("item", it)
                    offer = it.get("offers") or {}
                    offer = offer[0] if isinstance(offer, list) else offer
                    if it.get("startDate") and offer.get("url"):
                        day = datetime.datetime.fromisoformat(it["startDate"]).astimezone(TZ).date()
                        cache[url].setdefault(day, offer["url"])
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
    return cache[url]


def fetch_devold():
    """«Hva skjer» på Devoldfabrikken i Langevåg (Sula; rett utenfor Ålesund, eieren vil ha det med fast). WordPress/Elementor:
    oversikten lenker til /hva-skjer/<slug>/, og hver side har tittel, en datolinje («12. november 2026», «19-20. desember 2026»,
    «28. og 29. november 2026») og fritekst med klokkeslett («kl. 19:00», «Lørdag 19. desember kl. 11.00–16.00 og søndag
    20. desember kl. 12-17», «kl. 13.00, 14.00 og 15.00») og pris («Pris: 423,-»). Bare «Pris:» leses som pris, så standpriser
    o.l. ikke blir billettpris. Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        listing = get(DEVOLD + "/hva-skjer/")
    except Exception as e:
        warn(f"Klarte ikke å hente «Hva skjer» hos Devoldfabrikken: {e}")
        return None
    slugs = list(dict.fromkeys(re.findall(r'href="https://devoldfabrikken\.no/hva-skjer/([^"/?#]+)/"', listing)))
    months = r"(" + "|".join(MONTHS) + r")[a-zæøå]*"
    raw, bad, org_cache = [], 0, {}
    for sl in slugs:
        url = f"{DEVOLD}/hva-skjer/{sl}/"
        try:
            page = get(url)
            time.sleep(0.5)
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
            bad += 1
            continue
        text = page_text(page)
        if "Hva skjer på Devoldfabrikken >" not in text:
            continue
        body = text.split("Hva skjer på Devoldfabrikken >", 1)[1].split("\nFlere hendelser\n")[0].strip().split("\n")
        if len(body) < 2:
            continue
        title, when, desc = body[0], body[1], " ".join(body[2:])
        m = re.match(r"(\d{1,2})\.?(?:\s*(?:-|–|og)\s*(\d{1,2}))?\.\s*" + months + r"\s+(\d{4})", when, re.I)
        if not m:
            continue
        mo, y = MONTHS.index(m.group(3).lower()[:3]) + 1, int(m.group(4))
        try:
            days = [datetime.date(y, mo, d) for d in range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1)]
        except ValueError:
            continue
        if len(days) > 3:  # lange perioder er ikke enkeltarrangementer
            continue
        hm = r"(\d{1,2})(?:[.:](\d{2}))?"
        # Ett klokkeslett eller flere etter hverandre («kl. 13.00, 14.00 og 15.00»); «til kl. 23:00» er sluttid og telles ikke
        kl = r"(?<!til )\b(?:kl\.?|klokken)\s*(\d{1,2}(?:[.:]\d{2})?(?:\s*(?:,|og)\s*\d{1,2}[.:]\d{2})*)"
        slots_of = lambda txt: [(int(h), int(mi or 0)) for h, mi in re.findall(hm, txt)]
        # Egen tid per dag («19. desember kl. 11.00–16.00 og søndag 20. desember kl. 12-17»)
        per_day = {int(d): slots_of(x) for d, _, x in re.findall(r"(\d{1,2})\.\s*" + months + r"\s+(?:\d{4}\s+)?" + kl, desc, re.I)}
        # Ellers første klokkeslett i teksten
        t = re.search(kl, desc, re.I)
        times = slots_of(t.group(1)) if t else []
        amount = re.search(r"Pris:\s*(\d[\d\s]*?)\s*(?:kr|,-)", desc, re.I)
        kr = int(re.sub(r"\D", "", amount.group(1))) if amount else None
        price = (f"{kr} kr", kr, "") if amount \
            else ("Gratis", 0, "") if re.search(r"Pris:\s*Gratis|gratis inngang", desc, re.I) else ("", None, "")
        age = re.search(r"Aldersgrense:\s*(\d{1,2})", desc)
        ticket = re.search(r"https://tikkio\.com/events/\d+[^\s\"<]*", page)
        # Lenker siden bare til arrangørsiden på Tikkio (KaaB), finnes billettlenken per dato der
        org = re.search(r"https://tikkio\.com/organizer/\d+[\w-]*", page)
        by_day = tikkio_organizer(org.group(0), org_cache) if org and not ticket else {}
        for d in days:
            if d < today:
                continue
            tik = by_day.get(d)
            status = tikkio_event(tik) if tik else {"soldOut": False, "few": False}
            slots = per_day.get(d.day) or times or [None]
            for slot in slots:
                if slot and not (0 <= slot[0] < 24 and 0 <= slot[1] < 60):
                    slot = None
                raw.append({"name": title, "venue": DEVOLD_VENUE, "address": DEVOLD_ADDRESS,
                            "start": datetime.datetime(d.year, d.month, d.day, *(slot or (0, 0)), tzinfo=TZ),
                            "url": tik or (ticket.group(0) if ticket else url), "tickets": [], "noTime": not slot,
                            "soldOut": status["soldOut"], "few": status["few"],
                            "price": price, "cat": cat_rule(title) if cat_rule(title) not in (None, "klubb") else "happening",
                            "note": "I Langevåg (Sula)." + (f" {age.group(1)} år." if age else "")})
    if slugs and bad == len(slugs):
        warn("Klarte ikke å lese noen av arrangementsidene hos Devoldfabrikken. Sjekk om devoldfabrikken.no har endret siden.")
        return None
    if not slugs:
        warn("Fant ingen arrangementer på «Hva skjer» hos Devoldfabrikken. Sjekk om devoldfabrikken.no har endret siden.")
    print(f"Devoldfabrikken: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def fetch_vinobar():
    """Vinkurs og smakinger hos Vino Bar (Apotekergata 10). Arrangementene er produkter i nettbutikken (WooCommerce), og den åpne
    Store-API-en gir navn («Vinkurs Spania Rundt – 26.11.2026 kl. 1800»), pris og om det er utsolgt. Arrangementer på andre steder
    står i beskrivelsen: Fabrikken Kulturscene får det stedet, Molde er ikke med. Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        items = json.loads(get(VINOBAR + "/wp-json/wc/store/v1/products?per_page=100"))
    except Exception as e:
        warn(f"Klarte ikke å hente arrangementene til Vino Bar: {e}")
        return None
    raw = []
    for it in items:
        name = html.unescape(it.get("name", ""))
        m = re.search(r"(\d{1,2})\.(\d{1,2})\.(20\d\d)\s*(?:kl\.?\s*(\d{1,2})[.:]?(\d{2}))?", name)
        if not m:
            continue  # ikke et arrangement (gavekort o.l.)
        d = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        if d < today:
            continue
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", it.get("short_description", "") + " " + it.get("description", ""))))
        if re.search(r"\bMolde\b|Seilet", name + " " + text[:400], re.I):
            continue
        venue, address = (FABRIKKEN_VENUE, "") if re.search(r"Fabrikken", text[:400], re.I) else (VINOBAR_VENUE, VINOBAR_ADDRESS)
        title = re.sub(r"\s*[–-]?\s*(?:(?:man|tirs|ons|tors|fre|lør|søn)dag\s+)?\d{1,2}\.\d{1,2}\.20\d\d.*$", "", name, flags=re.I)
        title = re.sub(r"[\U0001F000-\U0001FFFF☀-➿]\s*", "", title).strip(" «»–-")
        price = (it.get("prices") or {}).get("price")
        minor = int((it.get("prices") or {}).get("currency_minor_unit") or 0)
        kr = int(price) // 10 ** minor if price and price.isdigit() else None
        hm = m.group(4) is not None
        raw.append({"name": title, "venue": venue, "address": address,
                    "start": datetime.datetime(d.year, d.month, d.day, int(m.group(4)) if hm else 0, int(m.group(5)) if hm else 0, tzinfo=TZ),
                    "url": it.get("permalink") or VINOBAR, "tickets": [], "soldOut": not it.get("is_in_stock", True), "noTime": not hm,
                    "cat": "happening", "price": (f"{kr} kr", kr, "") if kr else ("", None, "")})
    print(f"Vino Bar: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def fetch_sobra():
    """Programmet til Sobra Scene (Korsegata 6). Siden er Wix, og Wix Events legger arrangementene som JSON i HTML-en
    («"events":{"events":[...]}»): tittel, start (UTC), sted og billettlenke (ofte Billetto). Pris står ikke der.
    Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        page = get(SOBRA + "/program")
    except Exception as e:
        warn(f"Klarte ikke å hente programmet til Sobra Scene: {e}")
        return None
    dec, found = json.JSONDecoder(), {}
    for m in re.finditer(r'"events":\{"events":\[', page):
        try:
            for ev in dec.raw_decode(page[m.end() - 1:])[0]:
                found[ev.get("id")] = ev
        except ValueError:
            continue
    if not found:
        warn("Fant ikke arrangementene hos Sobra Scene. Sjekk om sobrascene.no har endret siden.")
        return None
    raw = []
    for ev in found.values():
        conf = (ev.get("scheduling") or {}).get("config") or {}
        if conf.get("scheduleTbd") or not conf.get("startDate"):
            continue
        st = datetime.datetime.fromisoformat(conf["startDate"].replace("Z", "+00:00")).astimezone(TZ)
        if st.date() < today:
            continue
        loc = (ev.get("location") or {}).get("name", "")
        if loc and "sobra" not in loc.lower():
            continue  # arrangementer andre steder
        reg = ev.get("registration") or {}
        ticket = (reg.get("external") or {}).get("registration", "")
        ticket = re.sub(r"\?utm_.*$", "", ticket)
        text = f"{ev.get('description', '')} {ev.get('about', '')}"
        free = re.search(r"\bgratis\b|fri inngang", text, re.I)
        raw.append({"name": html.unescape(ev.get("title", "")).strip(), "venue": SOBRA_VENUE, "address": SOBRA_ADDRESS, "start": st,
                    "url": ticket if safe_ticket(ticket) else f"{SOBRA}/event-details/{ev.get('slug', '')}",
                    "tickets": [], "soldOut": False, "group": "sobra-" + (ev.get("slug") or ev.get("id", "")),
                    "price": ("Gratis", 0, "") if free else ("", None, "")})
    print(f"Sobra Scene: {len(raw)} arrangementer", file=sys.stderr)
    return raw


def safe_ticket(url):
    return bool(re.match(r"https://[\w.-]+/", url or ""))


def viti_price(text):
    """Pris fra fritekstblokken til arrangementet («Pris: 60 kr», «Inngang: Vaksen kr 80» o.l.). Gir None hvis den ikke står der."""
    m = re.search(r"(?:Pris|Inngang)\s*:\s*([^\n]+)", text)
    if not m:
        return None
    line = re.sub(r"\s+", " ", m.group(1)).strip()
    num = re.search(r"(\d+)\s*(?:kr|,-)|kr\s*(\d+)|Vaks\w*\s*(\d+)", line)
    if not num:
        return ("Gratis", 0, "") if re.match(r"gratis", line, re.I) else None
    n = int(next(g for g in num.groups() if g))
    rest = re.sub(r"^(?:Vaks\w*\s*)?(?:kr\s*)?\d+\s*(?:kr|,-)?[.,\s]*", "", line).strip()
    return f"{n} kr", n, rest if len(rest) > 3 else ""


def fetch_viti():
    """Arrangementene til Viti (vitimusea.no/arrangement), bare de som er i Ålesund (Jugendstilsenteret og Sunnmøre museum).
    Sidene er Next.js og har strukturerte data (datoer, by, museum) i __next_f; prisen står i fritekst og leses der den finnes.
    Arrangementer som varer over flere dager (samleoppføringer som «Familiedager på museet») er ikke med.
    Gir None hvis siden ikke kunne leses."""
    today = datetime.datetime.now(TZ).date()
    try:
        listing = get(VITI + "/arrangement")
    except Exception as e:
        warn(f"Klarte ikke å hente arrangementene til Viti: {e}")
        return None
    slugs = list(dict.fromkeys(re.findall(r'href="/arrangement/([^"/]+)"', listing)))
    if not slugs:
        warn("Fant ikke arrangementlista hos Viti. Sjekk om vitimusea.no har endret siden.")
        return None
    raw, bad = [], 0
    for sl in slugs:
        url = f"{VITI}/arrangement/{sl}"
        try:
            page = get(url)
            time.sleep(0.5)
            flight = "".join(json.loads('"' + c + '"') for c in re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', page, re.S))
            name = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
            city = re.search(r'"selectCity":\{"cityName":"([^"]*)"', flight)
            museums = re.findall(r'"address":"[^"]*","mapLink":"[^"]*","name":"([^"]*)"', flight[flight.find('"selectCity"'):])
            dates = re.findall(r'"endDate":"([^"]+)","startDate":"([^"]+)"', flight)
            tour = flight.find('"tour":[')
            blocks = json.JSONDecoder().raw_decode(flight[tour + 7:])[0] if tour >= 0 else []
        except Exception as e:
            print("feil:", url, e, file=sys.stderr)
            bad += 1
            continue
        text = "\n".join("".join(c.get("text", "") for c in b.get("children", [])) for b in blocks if isinstance(b, dict))
        museum = next((m for m in museums if m in VITI_MUSEUMS), None)
        in_alesund = (city.group(1) == "Ålesund") if city and city.group(1) else bool(museum)  # tom by: gå etter museet
        if not (name and dates and museum and in_alesund):
            continue
        venue, address = VITI_MUSEUMS[museum]
        price = viti_price(text)
        cat = "barn" if re.search(r"familie|baby|barn", name.group(1), re.I) else "happening"
        for end, start in dates:
            st = datetime.datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone(TZ)
            en = datetime.datetime.fromisoformat(end.replace("Z", "+00:00")).astimezone(TZ)
            if st.date() < today or en.date() != st.date():
                continue
            raw.append({"name": html.unescape(name.group(1)).strip(), "venue": venue, "address": address, "start": st, "url": url,
                        "tickets": [], "soldOut": False, "cat": cat, "group": "viti-" + sl.strip("-"), "price": price})
    if bad == len(slugs):
        warn("Klarte ikke å lese noen av arrangementsidene hos Viti. Sjekk om vitimusea.no har endret siden.")
        return None
    print(f"Viti: {len(raw)} arrangementer i Ålesund", file=sys.stderr)
    return raw


def price_info(tickets):
    real = [(n, p) for n, p in tickets if not NOISE.search(n)]
    paid = [(n, p) for n, p in real if p > 0]
    if not paid:
        return ("Gratis", 0, "") if real else ("", None, "")
    regular = [p for n, p in paid if REGULAR.search(n)]
    base = int(max(regular) if regular else max(p for _, p in paid))
    discounts = sorted({(int(p), n) for n, p in paid if p < base})[:2]
    note = ("Rabatt: " + ", ".join(f"{n} {p} kr" for p, n in discounts) + ".") if discounts else ""
    return f"{base} kr", base, note


def fmt_day(d):
    return f"{d.day}. {MONTHS[d.month - 1]}"


def fetch_aafk():
    """Hjemmekamper fra terminlistene til AaFK (herrer og kvinner). Billettprisene ligger i TicketCo og hentes ikke."""
    today = datetime.datetime.now(TZ).date()
    events = []
    for url, team, pause in AAFK_TEAMS:
        if pause and today < pause:
            print(f"AaFK: {team} er satt på pause til {pause.isoformat()}", file=sys.stderr)
            continue
        try:
            page = get(url)
        except Exception as e:
            warn(f"Klarte ikke å hente terminlisten til AaFK ({url}): {e}")
            continue
        rows = re.findall(r'<tr class="[^"]*schedule__match(?:\s[^"]*)?"[^>]*>(.*?)</tr>', page, re.S)  # også «schedule__match--upcoming» (neste kamp)
        if not rows:  # ingen hjemmekamper er greit utenom sesongen, men en tom liste betyr at siden er endret
            warn(f"Fant ingen kamper i terminlisten til AaFK ({url}). Sjekk om aafk.no har endret siden.")
        for row in rows:
            m = re.search(r'item--teams">(.*?)</td>', row, re.S)
            d = re.search(r"<span>(\d{2})\.(\d{2})\.<span[^>]*>(\d{4})</span></span>\s*<span class=\"schedule__time\">\s*(\d{2}:\d{2})", row)
            if not m or not d or AAFK_VENUE not in row:
                continue
            teams = [t.strip() for t in re.sub(r"<[^>]+>", " ", m.group(1)).split(" - ")]
            if len(teams) != 2 or not teams[0].startswith(team):  # bare hjemmekamper
                continue
            day = datetime.date(int(d.group(3)), int(d.group(2)), int(d.group(1)))
            if day < today:
                continue
            link = re.search(r'ticket__button" href="([^"]+)"', row)
            lg = re.search(r'item--league[^>]*>(.*?)</td>', row, re.S)
            league = ""
            if lg:
                alt = re.search(r'alt="([^"]+)"', lg.group(1))
                league = html.unescape(alt.group(1) if alt else re.sub(r"<[^>]+>", " ", lg.group(1)))
                league = re.sub(r"\s*(-\s*)?\d{4}.*$", "", " ".join(league.split()))
            opponent = html.unescape(teams[1])
            events.append({
                "id": slug(f"aafk-{day.isoformat()}-{team}-{opponent}"),
                "date": day.isoformat(), "time": d.group(4),
                "title": f"{html.unescape(teams[0])} – {opponent}",
                "home": html.unescape(teams[0]), "away": opponent, "league": league,
                "venue": AAFK_VENUE, "address": "",
                "cat": "sport", "price": "", "priceMin": None, "soldOut": False,
                "note": "Fotball. Pris og billetter hos AaFK (TicketCo).",
                "uncertain": False,
                "url": html.unescape(link.group(1)) if link else url,
            })
    print(f"AaFK: {len(events)} hjemmekamper", file=sys.stderr)
    return events


def build_events(raw, overrides):
    groups = {}
    for r in raw:
        title = clean_title(r["name"])
        groups.setdefault((r.get("group") or norm_key(title), r["venue"]), []).append({**r, "title": title})
    events = []
    for (key, venue), shows in groups.items():
        shows.sort(key=lambda s: s["start"])
        first = shows[0]
        title_key = norm_key(first["title"])
        o = overrides.get(key) or overrides.get(title_key, {})
        price, price_min, disc = first.get("price") or price_info(first["tickets"])
        notes = [o.get("note", ""), first.get("note", "")]
        if re.search(r"\bDør", notes[0]) and notes[1].startswith("Dørene åpner"):
            notes[1] = ""  # overstyringen har allerede dørtiden (Tikkio-henteren legger den til selv)
        # Status per forestilling. Med 2–6 forestillinger og minst én status vises tidene som knapper med status på kortet
        # (i stedet for «Også kl.», «Utsolgt:» og «Flere forestillinger» i notatet)
        status = ["sold" if s["soldOut"] else "few" if s.get("few") else "" for s in shows]
        live = [x for x in status if x != "sold"]
        few = bool(live) and all(x == "few" for x in live)
        chips = 2 <= len(shows) <= 6 and any(status)
        extra_days = sorted({s["start"].date() for s in shows[1:]} - {first["start"].date()})
        same_day = [s["start"].strftime("%H:%M") for s in shows[1:] if s["start"].date() == first["start"].date()]
        if same_day and not chips:
            notes.append("Også kl. " + " og ".join(same_day) + ".")
        sold = [s for s in shows if s["soldOut"]]
        if sold and len(sold) < len(shows) and not chips:
            when = [s["start"].strftime("%H:%M") if s["start"].date() == first["start"].date() else fmt_day(s["start"].date()) for s in sold]
            notes.append("Utsolgt: " + ", ".join(dict.fromkeys(when)) + ".")
        if extra_days and not chips and not first.get("noDates"):
            listed = ", ".join(fmt_day(d) for d in extra_days[:5])
            notes.append(f"Flere forestillinger: {listed}" + (" m.fl." if len(extra_days) > 5 else "."))
        if o.get("discountNote", True):
            notes.append(disc)
        explicit = o.get("cat") or first.get("cat")
        rule = None if explicit else cat_rule(first["title"]) or parken_show(first.get("genre", ""))
        cat = explicit or rule or "konsert"
        chk = None
        if not explicit:
            want = genre_cats(first.get("genre", ""))
            if want and cat not in want and not parken_show(first.get("genre", "")):
                chk = f"Parken oppgir «{first['genre']}», men kategorien er {cat}"
            elif rule is None and not want:
                chk = f"ingen regel traff tittelen, gjettet {cat}"
        # Vakt for overstyringer: «date»/«time» gjelder bare så lenge kilden fortsatt har «fromDate»/«fromTime».
        # Har kilden endret seg til noe annet enn både originalen og vår rettelse, varsles eieren (én gang per endring).
        src_date = first["start"].date().isoformat()
        src_time = "" if first.get("noTime") else first["start"].strftime("%H:%M")
        ov_time = src_time
        if o.get("time"):
            if "fromTime" not in o or o["fromTime"] == src_time:
                ov_time = o["time"]
            elif src_time != o["time"]:
                warn(f"Kilden har endret klokkeslett for «{first['title']}» ({venue}): nå {src_time}, var {o['fromTime']}. Overstyringen ({o['time']}) er slått av; sjekk hos arrangøren og rett eller fjern den i data/overrides.json.")
        if o.get("date") and src_date not in (o.get("fromDate", src_date), o["date"]):
            warn(f"Kilden har endret dato for «{first['title']}» ({venue}): nå {src_date}, var {o['fromDate']}. Overstyringen ({o['date']}) er slått av; sjekk hos arrangøren og rett eller fjern den i data/overrides.json.")
        events.append({
            "id": slug(key + "-" + venue),
            # «date» i en overstyring retter en feil dato hos kilden, men bare så lenge kilden fortsatt har «fromDate»
            "date": (o["date"] if o.get("date") and first["start"].date().isoformat() == o.get("fromDate", first["start"].date().isoformat()) else first["start"].date().isoformat()),
            "time": ov_time,
            "title": o.get("title") or first["title"],
            # «venue»/«address» i en overstyring retter stedet når kilden oppgir feil sted (id-en beholder kildens sted)
            "venue": o.get("venue") or (first["at"][0] if first.get("at") else venue),
            "address": o.get("address", first["at"][1] if first.get("at") else first.get("address", "")),
            "cat": cat,
            **({"_chk": chk} if chk else {}),
            "price": price, "priceMin": price_min,
            "soldOut": all(s["soldOut"] for s in shows),
            **({"few": True} if few else {}),
            **({"shows": [[s["start"].strftime("%Y-%m-%d" if s.get("noTime") else "%Y-%m-%dT%H:%M"), x] for s, x in zip(shows, status)]} if chips else {}),
            # Parken merker nesten alt med «Få billetter igjen»; siden viser det derfor bare de siste to ukene
            # Hvilke forestillinger som er utsolgt når bare noen av dem er det (og tidene ikke vises som knapper), så forsiden kan merke hver dag riktig
            **({"soldShows": [s["start"].strftime("%Y-%m-%d" if s.get("noTime") else "%Y-%m-%dT%H:%M") for s in sold]} if sold and len(sold) < len(shows) and not chips else {}),
            **({"statusSrc": "parken"} if first.get("src") == "parken" and (few or chips) else {}),
            "note": " ".join(n for n in notes if n),
            "uncertain": bool(o.get("uncertain", first.get("uncertain", False))),
            "url": first["url"],
            # Senere forestillinger, så helgelister o.l. finner dem selv om første dato er tidligere
            **({"moreShows": [s["start"].strftime("%Y-%m-%d" if s.get("noTime") else "%Y-%m-%dT%H:%M") for s in shows[1:]]} if len(shows) > 1 else {}),
        })
    return events


def cat_rule(title):
    """Kategori ut fra ord i tittelen, eller None når ingen regel treffer (da gjettes «konsert» og eieren varsles)."""
    t = title.lower()
    if re.search(r"julebord|julebuffet|julegilde", t):
        return "julebord"
    if re.search(r"nations league", t):  # fotballkamper vist på storskjerm
        return "happening"
    if re.search(r"standup|stand-up|stand up|komiker|humor|komedie|comedy", t):
        return "standup"
    if re.search(r"quiz|bingo", t):
        return "quiz"
    if re.search(r"verksted|marked|festival|dans\b|romjulsdans|skifilm", t):
        return "happening"
    if re.search(r"klubb|halloween|husfest|\bdj\b|fest\b|party", t):
        return "klubb"
    if re.search(r"barn|familie", t):
        return "barn"
    return None


def guess_cat(title):
    return cat_rule(title) or "konsert"


# Sjangeren Parken oppgir på arrangementssiden (fbq_content_category). Den er bare et hint: den er ikke alltid riktig
# (f.eks. «Komedie» på en konsert), så den setter ikke kategorien, men gir et varsel når kategorien ikke stemmer.
GENRE_CAT = {"humor": "standup", "komedie": "standup", "foredrag": "happening", "barn": "barn", "teater": "show", "dans": "show",
             "konsert": "konsert", "musikk": "konsert", "klassisk": "konsert", "folkemusikk": "konsert", "julekonsert": "konsert"}


def genre_cats(genre):
    return {GENRE_CAT[g.strip().lower()] for g in genre.split(",") if g.strip().lower() in GENRE_CAT}


def parken_show(genre):
    """Dans, teater og foredrag hos Parken er «show» (eierens ønske), ikke konsert. Bare når det ikke står andre sjangre."""
    names = {g.strip().lower() for g in genre.split(",") if g.strip()}
    return "show" if names and names <= {"dans", "teater", "foredrag"} else None


def parken_genre(page):
    m = re.search(r'fbq_content_category" content="([^"]*)"', page)
    return html.unescape(m.group(1)).strip() if m else ""


def roll_forward(e):
    """Et manuelt arrangement med flere datoer (moreShows) flyttes til neste dato når den første har vært, så det ikke forsvinner."""
    today = datetime.datetime.now(TZ).date().isoformat()
    later = [m for m in e.get("moreShows", []) if m[:10] >= today]
    if e["date"] >= today or not later:
        return e
    nxt, rest = later[0], later[1:]
    e = {**e, "date": nxt[:10], "time": nxt[11:16] if len(nxt) > 10 else e.get("time", "")}
    if rest:
        e["moreShows"] = rest
    else:
        e.pop("moreShows", None)
    return e


def warn(msg):
    """Problemer som ikke stopper publiseringen, men som eieren bør vite om.
    I GitHub Actions skrives de til filen i SYNC_WARNINGS, og workflowen lager et issue."""
    print("ADVARSEL:", msg, file=sys.stderr)
    path = os.environ.get("SYNC_WARNINGS")
    if path:
        with open(path, "a") as f:
            f.write(f"- {msg}\n")


PAST_DAYS = 45


def last_date(e):
    """Siste dato arrangementet går (første dato eller siste i moreShows)."""
    return max([e["date"]] + [m[:10] for m in e.get("moreShows", [])])


def update_past(old_events, new_events, today):
    """Arrangementer som er over, huskes i PAST_DAYS dager i data/past.json, så siden deres (arrangement/<id>/)
    kan vise «Dette arrangementet er over» i stedet for 404. Arrangementer som forsvinner før datoen (avlyst, kilde nede) tas ikke med."""
    path = DATA / "past.json"
    past = {e["id"]: e for e in json.loads(path.read_text())["events"]} if path.exists() else {}
    ids = {e["id"] for e in new_events}
    for e in old_events:
        if e["id"] not in ids and last_date(e) <= today.isoformat():
            past[e["id"]] = {**e, "last": last_date(e)}
    cutoff = (today - datetime.timedelta(days=PAST_DAYS)).isoformat()
    kept = sorted((e for i, e in past.items() if i not in ids and e["last"] >= cutoff), key=lambda e: (e["last"], e["id"]))
    path.write_text(json.dumps({"events": kept}, ensure_ascii=False, indent=1) + "\n")
    return len(kept)


def url_key(url):
    """Lenken uten det som endres med tittelen: Tikkio har tittelen i adressen («/events/66161-karpe-...»), men nummeret står fast."""
    m = re.match(r"https://tikkio\.com/events/(\d+)", url or "")
    return "tikkio:" + m.group(1) if m else (url or "")


def merge_tikkio(events, others):
    """Samme Tikkio-arrangement (lenke og dato) kan også stå i manual.json eller hos Devoldfabrikken. Den håndskrevne versjonen
    vinner, men får pris og utsolgt-status fra Tikkio når den mangler. Gir Tikkio-listen uten dobbeltgjengerne."""
    by_key = {}
    for e in others:
        if url_key(e.get("url")).startswith("tikkio:"):
            by_key.setdefault((url_key(e["url"]), e["date"]), e)
    kept = []
    for e in events:
        o = by_key.get((url_key(e["url"]), e["date"]))
        if not o:
            kept.append(e)
            continue
        if not o.get("price") and e["price"]:
            o["price"], o["priceMin"] = e["price"], e["priceMin"]
        # Et flerdagerspass er ikke én dag: statusen gjelder bare når det håndskrevne er hele arrangementet
        if sum(url_key(x.get("url")) == url_key(e["url"]) for x in others) == 1:
            o["soldOut"] = o.get("soldOut") or e["soldOut"]
            if e.get("few") and not o["soldOut"]:
                o["few"] = True
    return kept


def title_words(e):
    """Ordene i tittelen som skiller arrangementet fra andre: uten årstall («Julejazz 26»), «utsolgt», «få plasser igjen», «Part 1: 13.00-16.00» o.l."""
    t = re.sub(r"\(?\b(part|del)\s*\d.*?(\)|$)", " ", e["title"], flags=re.I)
    t = re.sub(r"\b(utsolgt|få (plasser|billetter) igjen|ekstra(konsert|show|forestilling))\b", " ", t, flags=re.I)
    year = e["date"][:4]
    return {w for w in slug(t).split("-") if w not in (year, year[2:], "")}


def occurrences(e):
    """Alle forestillinger som (dato, klokkeslett); tomt klokkeslett når det ikke er oppgitt."""
    return [(e["date"], e.get("time") or "")] + [(m[:10], m[11:16]) for m in e.get("moreShows", [])]


def near(a, b):
    """Samme dag og høyst en time fra hverandre (dørtid mot konsertstart), eller uten klokkeslett hos en av dem."""
    if a[0] != b[0]:
        return False
    if not (a[1] and b[1]):
        return True
    mins = [int(t[:2]) * 60 + int(t[3:]) for t in (a[1], b[1])]
    return abs(mins[0] - mins[1]) <= 60


def merge_twins(events, manual_ids):
    """Samme arrangement fra to kilder med litt ulik tittel («JULEJAZZ» hos Fabrikken, «Julejazz 26» på Tikkio) skal stå én gang.
    Slås sammen når sted og tid stemmer og titlene har de samme ordene, eller den ene tittelen er en del av den andre.
    Håndskrevet vinner, så den med pris, så den første i lista (Tikkio). Like titler på samme nettsted er egne forestillinger
    og røres ikke. Gir (arrangementer, {borte id: id som ble beholdt}, [par som ligner, men ikke er sikre])."""
    by_id = {}
    for e in events:  # en kilde som ikke svarer, gir forrige versjon, som også kan ligge i manual.json: samme id bare én gang
        if e["id"] not in by_id or e["id"] in manual_ids:
            by_id[e["id"]] = e
    ranked = sorted(by_id.values(), key=lambda e: (e["id"] not in manual_ids, e.get("priceMin") is None, -len(occurrences(e))))
    host = lambda e: urllib.parse.urlparse(e.get("url") or "").netloc.removeprefix("www.")
    kept, twins, maybe = [], {}, []
    for e in ranked:
        words, occ = title_words(e), occurrences(e)
        for k in kept:
            if host(e) == host(k) and e.get("url") != k.get("url"):
                continue
            kw, kocc = title_words(k), occurrences(k)
            common = words & kw
            if not common or not any(near(a, b) for a in occ for b in kocc):
                continue
            same_place = e["venue"].casefold() == k["venue"].casefold()
            timed = e.get("time") and k.get("time")
            alike = words == kw or (timed and host(e) != host(k) and common in (words, kw) and any(len(w) > 3 for w in common))
            covered = all(any(near(a, b) for b in kocc) for a in occ)
            if same_place and alike and covered:
                twins[e["id"]] = k["id"]
                if not k.get("price") and e.get("price"):
                    k["price"], k["priceMin"] = e["price"], e.get("priceMin")
                if e.get("soldOut") and len(kocc) == len(occ) == 1:
                    k["soldOut"] = True
                k["address"] = k.get("address") or e.get("address", "")
                times = {t for d, t in kocc if d == e["date"]}
                doors = re.search(r"Dørene åpner (?:kl\. )?(\d\d)[.:](\d\d)", k.get("note", ""))
                if not k.get("time") and e.get("time") and e["date"] == k["date"]:
                    k["time"] = e["time"]
                elif e.get("time") and e["time"] not in times and not (doors and ":".join(doors.groups()) == e["time"]):
                    k["uncertain"] = True
                    k["note"] = (k.get("note", "") + f" Kildene er uenige om klokkeslettet: {k['time']} og {e['time']}. Sjekk hos arrangøren.").strip()
                break
            if host(e) != host(k) and (alike and (same_place or words == kw and any(len(w) > 4 for w in words)) or same_place and timed and any(len(w) > 4 for w in common)):
                maybe.append((e, k))
        else:
            kept.append(e)
    keep = {id(e) for e in kept}
    return [e for e in by_id.values() if id(e) in keep], twins, maybe


def update_renamed(old_events, new_events, today, twins=None):
    """Når en arrangør endrer tittelen, får arrangementet ny id og ny adresse (arrangement/<id>/). Gamle id-er huskes i
    data/renamed.json (gammel id -> ny id), så pages.py kan sende folk og Google videre fra den gamle adressen. Arrangementet
    kjennes igjen på samme lenke og dato (som «addedAt» i main()). Glemmes PAST_DAYS dager etter siste dato, som past.json."""
    path = DATA / "renamed.json"
    renamed = json.loads(path.read_text()) if path.exists() else {}
    ids = {e["id"] for e in new_events}
    by_key = {}
    for e in new_events:
        if e.get("url"):
            by_key.setdefault((url_key(e["url"]), e["date"]), []).append(e)
    for e in old_events:
        hits = by_key.get((url_key(e.get("url")), e["date"]), []) if e.get("url") else []
        if e["id"] not in ids and len(hits) == 1 and hits[0]["id"] != e["id"]:
            renamed[e["id"]] = {"to": hits[0]["id"], "last": last_date(hits[0])}
    # Dobbeltgjengere som er slått sammen (merge_twins): den gamle siden sender videre til den som ble beholdt
    new = {e["id"]: e for e in new_events}
    for e in old_events:
        to = (twins or {}).get(e["id"])
        if to in new:
            renamed[e["id"]] = {"to": to, "last": last_date(new[to])}
    # Bytter den nye tittelen igjen, skal også de eldste adressene peke på den nyeste
    for _ in range(5):
        for old_id, r in renamed.items():
            if r["to"] in renamed and renamed[r["to"]]["to"] != old_id:
                r["to"] = renamed[r["to"]]["to"]
    live = {e["id"]: e for e in new_events}
    for r in renamed.values():
        if r["to"] in live:
            r["last"] = last_date(live[r["to"]])
    cutoff = (today - datetime.timedelta(days=PAST_DAYS)).isoformat()
    kept = {i: r for i, r in sorted(renamed.items()) if i not in ids and r["to"] != i and r["last"] >= cutoff}
    path.write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n")
    return kept


def gone_limit():
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)
    return t.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def main():
    overrides = json.loads((DATA / "overrides.json").read_text())
    manual = json.loads((DATA / "manual.json").read_text())
    old_path = DATA / "events.json"
    old = json.loads(old_path.read_text()) if old_path.exists() else {"events": [], "meta": {}}
    first_seen = {e["id"]: e.get("addedAt") for e in old["events"]}
    # Endres tittelen (og dermed id-en), kjenner vi arrangementet igjen på lenke og dato, så det ikke ser nytt ut
    seen_url = {(url_key(e["url"]), e["date"]): e.get("addedAt") for e in old["events"] if e.get("url")}
    # Arrangementer som har falt ut en kort stund (en side som ikke svarte), husket i 30 dager: id -> [addedAt, borte siden]
    gone = {i: v for i, v in old["meta"].get("gone", {}).items() if v[1] >= gone_limit()}
    for i, (added_at, _) in gone.items():
        first_seen.setdefault(i, added_at)

    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    today = datetime.datetime.now(TZ).date().isoformat()
    events = build_events(fetch_tikkio(), overrides)
    if not events:
        sys.exit("Fant ingen arrangementer på Tikkio – beholder forrige versjon.")
    parken = build_events(fetch_parken(), overrides)
    if parken and PARKEN_FAILED:
        # Sider som ikke svarte denne gangen: behold det vi hadde, så arrangementene ikke forsvinner og senere ser nye ut
        have = {e["id"] for e in parken}
        kept = [e for e in old["events"] if e.get("url") in PARKEN_FAILED and e["date"] >= today and e["id"] not in have]
        parken += kept
        print(f"Parken: {len(PARKEN_FAILED)} sider svarte ikke, beholdt {len(kept)} arrangementer fra forrige gang", file=sys.stderr)
    if not parken:
        warn("Fikk ingen arrangementer fra Parken kulturhus. Siden viser reserven i data/manual.json, som kan være utdatert.")
    aafk = fetch_aafk()
    events += aafk
    damp_raw = fetch_dampsentralen()
    if damp_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        damp = [e for e in old["events"] if e["venue"] == DAMP_VENUE and e["date"] >= today]
    else:
        damp = build_events(damp_raw, overrides)
    oc_raw = fetch_oconnors()
    if oc_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        oconnors = [e for e in old["events"] if e["venue"] == OCONNORS_VENUE and e["date"] >= today]
    else:
        oconnors = build_events(oc_raw, overrides)
        for e in oconnors:
            if e["priceMin"] and any(r.get("gratis") for r in oc_raw) and "quiz" in e["title"].lower():
                e["uncertain"] = True
                e["note"] = (e["note"] + " " if e["note"] else "") + f"Oversikten deres sier kl. 20 og gratis, men arrangementssiden sier kl. {e['time']} og {e['price']}. Sjekk hos O'Connor's."
    viti_raw = fetch_viti()
    if viti_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        viti = [e for e in old["events"] if e["venue"] in {v for v, _ in VITI_MUSEUMS.values()} and e["date"] >= today]
    else:
        viti = build_events(viti_raw, overrides)
    lr_raw = fetch_livrore()
    if lr_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        livrore = [e for e in old["events"] if e["venue"] == LIVRORE_VENUE and e["date"] >= today]
    else:
        livrore = build_events(lr_raw, overrides)
    fab_raw = fetch_fabrikken()
    if fab_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        fabrikken = [e for e in old["events"] if e["venue"] == FABRIKKEN_VENUE and e["date"] >= today]
    else:
        fabrikken = build_events(fab_raw, overrides)
    vino_raw = fetch_vinobar()
    if vino_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        vinobar = [e for e in old["events"] if e["url"].startswith(VINOBAR) and e["date"] >= today]
    else:
        vinobar = build_events(vino_raw, overrides)
    # Vino Bar arrangerer noe på Fabrikken (Ålesund bobler); Vino Bar har pris og status, så den versjonen vinner
    vino_keys = {(e["date"], norm_key(e["title"])) for e in vinobar}
    fabrikken = [e for e in fabrikken if (e["date"], norm_key(e["title"])) not in vino_keys]
    sobra_raw = fetch_sobra()
    if sobra_raw is None:
        sobra = [e for e in old["events"] if e["venue"] == SOBRA_VENUE and e["date"] >= today and not e["url"].startswith("https://tikkio")]
    else:
        sobra = build_events(sobra_raw, overrides)
    forum_raw = fetch_forum()
    if forum_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        forum = [e for e in old["events"] if e["venue"] == FORUM_VENUE and e["date"] >= today]
    else:
        forum = build_events(forum_raw, overrides)
    devold_raw = fetch_devold()
    if devold_raw is None:  # siden svarte ikke: behold det vi hadde fra forrige gang
        devold = [e for e in old["events"] if e["venue"] == DEVOLD_VENUE and e["date"] >= today]
    else:
        devold = build_events(devold_raw, overrides)
    manual = [roll_forward(e) for e in manual]
    events = merge_tikkio(events, manual + devold)
    # Samme arrangement kan ligge både på Tikkio og hos Parken; Tikkio har billettprisene
    seen = {(e["date"], norm_key(e["title"])) for e in events}
    events += [e for e in parken if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in damp if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in oconnors if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in viti if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in fabrikken if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in livrore if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in forum if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in vinobar if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in sobra if (e["date"], norm_key(e["title"])) not in seen]
    events += [e for e in devold if (e["date"], norm_key(e["title"])) not in seen]
    # Manuelle Parken-arrangementer er reserve når Parken-siden (eller én av undersidene) ikke svarer
    parken_ids = {e["id"] for e in parken}
    events += [e for e in manual if e["date"] >= today and e["id"] not in parken_ids]

    for e in events:
        e["venue"] = SAME_VENUE.get(e["venue"].casefold(), e["venue"])
    events, twins, maybe = merge_twins(events, {e["id"] for e in manual})
    for gone_id, kept_id in twins.items():
        print(f"Slått sammen: {gone_id} -> {kept_id}", file=sys.stderr)
    pairs = [f"{a['title']} og {b['title']} ({a['venue']}, {a['date']})" for a, b in maybe
             if first_seen and not (a["id"] in first_seen and b["id"] in first_seen)]
    if pairs:
        warn("Mulige doble arrangementer (rett tittelen på det ene i data/overrides.json hvis de er det samme): " + "; ".join(pairs))

    # Ikke alle Tikkio-arrangementer har adresse; bruk den fra et annet arrangement på samme scene
    known = {e["venue"]: e["address"] for e in events if e.get("address")}
    for e in events:
        e["address"] = e.get("address") or known.get(e["venue"], "")

    seeded_at = old["meta"].get("seededAt") or now
    # Første gang en ny kilde gir treff, regnes alt derfra som startprogram og ikke som NYTT
    sources = set(old["meta"].get("sources", ["tikkio"]))
    fresh_source = {e["id"] for e in parken} if parken and "parken" not in sources else set()
    if aafk and "aafk" not in sources:
        fresh_source |= {e["id"] for e in aafk}
    if damp and "dampsentralen" not in sources:
        fresh_source |= {e["id"] for e in damp}
    if oconnors and "oconnors" not in sources:
        fresh_source |= {e["id"] for e in oconnors}
    if viti and "viti" not in sources:
        fresh_source |= {e["id"] for e in viti}
    if fabrikken and "fabrikken" not in sources:
        fresh_source |= {e["id"] for e in fabrikken}
    if livrore and "livrore" not in sources:
        fresh_source |= {e["id"] for e in livrore}
    for name, evs in (("vinobar", vinobar), ("sobra", sobra)):
        if evs and name not in sources:
            fresh_source |= {e["id"] for e in evs}
        if evs:
            sources.add(name)
    if forum and "forum" not in sources:
        fresh_source |= {e["id"] for e in forum}
    if forum:
        sources.add("forum")
    if livrore:
        sources.add("livrore")
    if fabrikken:
        sources.add("fabrikken")
    if viti:
        sources.add("viti")
    if oconnors:
        sources.add("oconnors")
    if damp:
        sources.add("dampsentralen")
    if parken:
        sources.add("parken")
    if aafk:
        sources.add("aafk")
    added = 0
    check = []
    for e in events:
        known = first_seen.get(e["id"]) or seen_url.get((url_key(e["url"]), e["date"]))
        is_new = not known and e["id"] not in first_seen and e["id"] not in fresh_source and not e.get("addedAt")
        e["addedAt"] = known or e.get("addedAt") or (now if is_new else seeded_at)
        added += is_new
        why = e.pop("_chk", None)
        if why and is_new and first_seen:
            check.append(f"{e['title']} ({e['venue']}, {e['date']}): {why}")
    if check:
        warn("Sjekk kategorien på nye arrangementer (rett den i data/overrides.json hvis den er feil): " + "; ".join(check))
    # Tikkio-arrangementer vi siler bort, men som kan være i Ålesund: varsle én gang per lenke
    checked = set(old["meta"].get("tikkioChecked", []))
    unsure = [(u, t) for u, t in UNSURE if u not in checked]
    if unsure and "tikkioChecked" in old["meta"]:
        warn("Tikkio har arrangementer som ikke er tatt med, men som kan være i Ålesund (legg inn sted i ALESUND_VENUES i sync.py eller i manual.json hvis de skal med): "
             + "; ".join(f"{t} {u}" for u, t in unsure))
    ids = {e["id"] for e in events}
    gone.update({e["id"]: [e["addedAt"], now] for e in old["events"]
                 if e["id"] not in ids and e["date"] >= today and e.get("addedAt") and e["id"] not in gone})
    gone = {i: v for i, v in gone.items() if i not in ids}
    meta = {
        "gone": gone,
        "tikkioChecked": sorted(checked | {u for u, _ in UNSURE}),
        "updatedAt": now,
        "seededAt": seeded_at,
        "lastAdded": added if first_seen else 0,
        "sources": sorted(sources),
    }
    events.sort(key=lambda e: (e["date"], e["time"] or "99"))
    # Et kraftig fall i antall arrangementer tyder på at en kilde har endret seg og ikke leses riktig lenger
    before = sum(e["date"] >= today for e in old["events"])
    if before >= 20 and len(events) < before * 0.6:
        warn(f"Antall arrangementer falt fra {before} til {len(events)}. Sjekk om Tikkio eller Parken har endret sidene sine.")
    old_path.write_text(json.dumps({"meta": meta, "events": events}, ensure_ascii=False, indent=1) + "\n")
    update_past([e for e in old["events"] if e["id"] not in twins], events, datetime.datetime.now(TZ).date())
    update_renamed(old["events"], events, datetime.datetime.now(TZ).date(), twins)
    print(f"{len(events)} arrangementer, {meta['lastAdded']} nye")


if __name__ == "__main__":
    main()
