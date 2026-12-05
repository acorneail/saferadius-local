#!/usr/bin/env python3
"""SafeRadius Local: weekly crime and news digest builder (LOCAL ONLY).

Schedule (Aaron, Nov 18 2026): look up data Sunday night, send Monday 7 AM ET.
This script:
  1. Fetches the last N days (default 7) of public-safety items from APPROVED sources
     only (see SOURCES.md). It honors robots.txt and identifies itself.
  2. Keeps ONLY headline, source, date, link and a town/area tag. Article text is
     never stored or copied (summaries are read in memory only to tag the town).
  3. Holds back (does not email) any headline that looks like it contains a
     person's name, an exact street address, or alarming wording, for human review.
  4. Saves the week's data to digest/data/YYYY-MM-DD.json.
  5. Renders per-subscriber HTML + plain-text emails. Each subscriber gets their
     town(s) first, then the rest of Lapeer County.
  6. Sending is a stub. Nothing is sent by this script.

Registry content is OFF (REGISTRY_ENABLED = False). Do not enable it until
Offenders.io confirms Michigan redistribution permission in writing AND legal
review is complete AND Aaron confirms in chat.

Usage:
  python3 build_digest.py --preview            # fetch real items, render sample preview
  python3 build_digest.py --fetch-only         # fetch + save data JSON only
  python3 build_digest.py --subscribers subs.json --out outbox/   # render per-subscriber files
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET_TZ = ZoneInfo("America/New_York")
HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
PREVIEW_DIR = HERE / "preview"
STATE_DIR = HERE / "state"

USER_AGENT = "SafeRadiusLocalDigest/0.1 (+https://saferadiuslocal.com; weekly headline digest)"
REQUEST_DELAY_S = 2.0          # polite delay between requests to the same host
TIMEOUT_S = 20

# --- Registry: DISABLED -----------------------------------------------------
# Registry sends stay disabled until Offenders.io confirms in writing that it has
# Michigan redistribution permission, plus legal review, plus Aaron's OK in chat.
# No registry fetching code exists here on purpose.
REGISTRY_ENABLED = False


def build_registry_section(*_args, **_kwargs):
    """Disabled stub. Must stay disabled until permission + legal review."""
    if not REGISTRY_ENABLED:
        return None
    raise NotImplementedError("Registry section not built (permission + legal review pending).")


# --- Brand -------------------------------------------------------------------
NAVY = "#042048"
NAVY_2 = "#0b2f5e"
TEAL = "#0C8092"
TEAL_INK = "#086b7a"
TEAL_50 = "#e9f5f7"
INK = "#0f1c2e"
INK_2 = "#405066"
INK_3 = "#5f6f84"
LINE = "#dce6ee"
BG = "#f5f9fb"
# Hosted on the live site (images/logo-header-sm.png, 480x120). Emails need an absolute URL.
LOGO_URL = "https://saferadiuslocal.com/images/logo-header-sm.png"
SITE_URL = "https://saferadiuslocal.com"

# --- Geography -----------------------------------------------------------------
# Lapeer County residential ZIPs (Hadley 48440 is PO-box only, not included).
ZIP_TO_TOWN = {
    "48003": "Almont", "48412": "Attica", "48421": "Columbiaville", "48428": "Dryden",
    "48444": "Imlay City", "48446": "Lapeer", "48455": "Metamora", "48461": "North Branch",
    "48464": "Otter Lake", "48727": "Clifford", "48760": "Silverwood",
}
TOWNS = list(ZIP_TO_TOWN.values())
# Townships / villages -> the ZIP town they mostly fall in (area tag only).
AREA_ALIASES = {
    "Lapeer Township": "Lapeer", "Mayfield Township": "Lapeer", "Elba Township": "Lapeer",
    "Oregon Township": "Lapeer", "Deerfield Township": "Lapeer",
    "Almont Township": "Almont", "Attica Township": "Attica", "Imlay Township": "Imlay City",
    "Arcadia Township": "Attica", "Dryden Township": "Dryden", "Metamora Township": "Metamora",
    "Hadley Township": "Metamora", "Hadley": "Metamora",
    "Marathon Township": "Columbiaville", "Otter Lake": "Otter Lake",
    "Burlington Township": "North Branch", "Burnside Township": "North Branch",
    "North Branch Township": "North Branch", "Goodland Township": "Imlay City",
    "Rich Township": "Silverwood",
}
COUNTYWIDE = "Lapeer County (countywide)"

# --- Sources (see SOURCES.md for why each is approved or rejected) ---------------
SOURCES = [
    {
        "id": "county-press",
        "name": "The County Press",
        "kind": "wp_rss",
        "url": "https://countypress.com/category/news/feed/",
        "home": "https://countypress.com/",
        "lapeer_local": True,     # Lapeer County's own paper
        "max_pages": 12,
        "enabled": True,
    },
    {
        "id": "city-of-lapeer",
        "name": "City of Lapeer",
        "kind": "revize_newslist",
        "url": "https://www.ci.lapeer.mi.us/newslist.php",
        "home": "https://www.ci.lapeer.mi.us/",
        "lapeer_local": True,
        "default_town": "Lapeer",
        "enabled": True,
    },
    # Rejected / not automated (kept here so nobody re-adds them by accident):
    # Google News RSS  - robots.txt disallows /rss for all agents; links are redirects.
    # WNEM (Gray)      - terms forbid automated collection and linking without written consent.
    # MLive (Advance)  - terms forbid automated access, periodic caching and aggregation.
    # ABC12 (Allen)    - terms: personal, non-commercial use only; no republishing. Ask first.
    # Michigan State Police (michigan.gov) - returns 403 to automated clients. Link-out only.
    # Lapeer County Sheriff - no news page or feed on lapeercountymi.gov (Facebook/app only).
]

# Public-safety filter (headline / category / URL slug).
SAFETY_TERMS = [
    r"police", r"sheriff", r"deput", r"trooper", r"\bmsp\b", r"state police", r"arrest",
    r"charged", r"charges", r"arraign", r"sentenc", r"\bcourt\b", r"jail", r"prison", r"crime",
    r"criminal", r"incident", r"investigat", r"crash", r"collision", r"accident", r"fatal",
    r"\bfire\b", r"fires\b", r"blaze", r"burn", r"rescue", r"emergenc", r"\bems\b", r"ambulance",
    r"theft", r"larceny", r"burglar", r"robber", r"stolen", r"fraud", r"scam", r"assault",
    r"shooting", r"stabbing", r"weapon", r"\bowi\b", r"drunk", r"impaired", r"drug", r"overdose",
    r"narcotic", r"missing", r"amber alert", r"lockdown", r"threat", r"vandal", r"arson",
    r"safety", r"product recall", r"warning", r"smoke alarm", r"carbon monoxide", r"911",
    r"traffic stop", r"road closure", r"detour", r"public health", r"outbreak", r"chickenpox",
    r"measles", r"boil water", r"evacuat", r"severe weather", r"tornado",
]
SAFETY_RE = re.compile("|".join(SAFETY_TERMS), re.I)
# Community events that mention a fire dept, police, etc. but aren't public-safety news.
NOT_SAFETY_RE = re.compile(r"\b(parade|auxiliary|gala|fundraiser|pancake|breakfast|dinner|open house|"
                           r"class|concert|raffle|toy drive|food drive|santa|christmas light|award|honor|retire)", re.I)
# Places outside Lapeer County that show up in nearby coverage; items about only these are dropped.
OUTSIDE_RE = re.compile(r"\b(otisville|flint|genesee|davison|grand blanc|fenton|burton|mount morris|clio|"
                        r"oakland county|oxford|lake orion|orion township|ortonville|holly|macomb|romeo|"
                        r"sanilac|marlette|brown city|tuscola|mayville|st\.? clair|port huron|capac|"
                        r"emmett|saginaw|bay city|detroit|lansing)\b", re.I)


def is_public_safety(*texts: str) -> bool:
    blob = " ".join(texts)
    return bool(SAFETY_RE.search(blob)) and not NOT_SAFETY_RE.search(blob)


def outside_county(title: str, link: str) -> bool:
    blob = f"{title} {link.replace('-', ' ')}"
    has_lapeer = re.search(r"\b(lapeer|" + "|".join(re.escape(t) for t in TOWNS + list(AREA_ALIASES)) + r")\b", blob, re.I)
    return bool(OUTSIDE_RE.search(blob)) and not has_lapeer

# Hold-for-review checks (headline is the publisher's; we never rewrite it).
SCARY_RE = re.compile(r"\b(horrific|terrifying|gruesome|brutal|grisly|shocking|nightmare|"
                      r"monster|predator|bloodbath|massacre|rampage|terror)\b", re.I)
ADDRESS_RE = re.compile(r"\b\d{2,6}\s+(?:[NSEW]\.?\s+)?[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\s+"
                        r"(?:St|Street|Rd|Road|Ave|Avenue|Dr|Drive|Ln|Lane|Ct|Court|Blvd|Hwy|Way|Trail|Pl)\b")
# Words that can appear capitalized in a headline without being a person's name.
CAP_OK = set("""
lapeer county city township village police department dept sheriff sheriff's office state michigan
msp fire rescue authority court circuit district probate township's commission commissioners board
imlay almont attica columbiaville dryden metamora north branch otter lake clifford silverwood hadley
oregon elba mayfield deerfield marathon burlington burnside goodland rich arcadia mi m-24 m-53 m-90 i-69
dda downtown park street road avenue drive christmas thanksgiving halloween fest festival parade
mclaren region hospital health community schools school high middle elementary library mcfarland
national guard american red cross united way kiwanis optimist rotary lions club amvets vfw legion
gallery county's lapeer's monday tuesday wednesday thursday friday saturday sunday january february march
april may june july august september october november december the a an of in on at for to and with
is are was be by from new old first annual one two three four five six seven eight nine ten incidents
incident fatal man woman teen crash fire news update notice public meeting safety week weekly
dnr mdot dte consumers energy ups usps fbi atf dea epa fema icac task force unit division
""".split())


# --- Small helpers ---------------------------------------------------------------
_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}
_last_hit: dict[str, float] = {}


def robots_ok(url: str) -> bool:
    parts = urllib.parse.urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.parse(_get(base + "/robots.txt").decode("utf-8", "ignore").splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                rp.disallow_all = True      # treat auth/forbidden robots as "keep out"
            else:
                rp.allow_all = True         # 404 etc: no robots rules
        except Exception:
            rp = None                       # robots unreachable after retries: don't fetch
        _robots[base] = rp
    rp = _robots[base]
    return bool(rp and rp.can_fetch(USER_AGENT, url))


def fetch(url: str) -> bytes:
    if not robots_ok(url):
        raise PermissionError(f"robots.txt disallows {url}")
    return _get(url)


def _get(url: str) -> bytes:
    host = urllib.parse.urlsplit(url).netloc
    wait = REQUEST_DELAY_S - (time.time() - _last_hit.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                               "Accept": "application/rss+xml, application/xml, text/html;q=0.8"})
    last_err = None
    for attempt in range(6):            # retry transient TLS/network drops, with backoff
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise                       # real HTTP answers (403/404/429) are not retried
        except (urllib.error.URLError, OSError) as e:
            last_err = e
            time.sleep(REQUEST_DELAY_S * (attempt + 2))
        finally:
            _last_hit[host] = time.time()
    raise last_err


def canonical_url(url: str) -> str:
    """Strip tracking params and fragments so the link goes to the original page."""
    p = urllib.parse.urlsplit(url.strip())
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query)
         if not k.lower().startswith(("utm_", "fbclid", "gclid", "mc_"))]
    return urllib.parse.urlunsplit((p.scheme or "https", p.netloc.lower(), p.path, urllib.parse.urlencode(q), ""))


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", s or ""))


def tag_town(*texts: str, default: str | None = None) -> str:
    blob = " ".join(t for t in texts if t)
    slugblob = blob.replace("-", " ")
    for alias, town in sorted(AREA_ALIASES.items(), key=lambda kv: -len(kv[0])):
        if re.search(r"\b" + re.escape(alias) + r"\b", slugblob, re.I):
            return town
    for town in sorted(TOWNS, key=len, reverse=True):
        if re.search(r"\b" + re.escape(town) + r"\b", slugblob, re.I):
            if town == "Lapeer" and re.search(r"\blapeer county\b", slugblob, re.I) and \
               not re.search(r"\b(city of lapeer|lapeer police|in lapeer\b|downtown lapeer)", slugblob, re.I):
                continue
            return town
    return COUNTYWIDE if default is None else default


def review_flags(title: str) -> list[str]:
    flags = []
    if SCARY_RE.search(title):
        flags.append("alarming wording")
    if ADDRESS_RE.search(title):
        flags.append("possible street address")
    words = re.findall(r"[A-Za-z][A-Za-z.'\-]*", title)
    run = 0
    for i, w in enumerate(words):
        lw = w.lower().strip(".'").removesuffix("'s")
        is_cap = w[0].isupper() and (i > 0 or title.isupper())
        if is_cap and lw not in CAP_OK and len(lw) > 1:
            run += 1
            if run >= 2:
                flags.append("possible person's name")
                break
        else:
            run = 0
    if re.search(r"\b(Dr|Mr|Mrs|Ms|Sgt|Lt|Det|Officer|Deputy|Trooper|Judge)\.?\s+[A-Z]", title):
        if "possible person's name" not in flags:
            flags.append("possible person's name")
    return flags


# --- Source fetchers ---------------------------------------------------------------
def fetch_wp_rss(src: dict, cutoff: dt.datetime, log: list) -> list[dict]:
    items = []
    for page in range(1, src.get("max_pages", 5) + 1):
        url = src["url"] + (f"?paged={page}" if page > 1 else "")
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:
            log.append(f"{src['id']}: page {page} failed: {e}")
            break
        page_items = root.findall(".//item")
        if not page_items:
            break
        oldest = None
        for it in page_items:
            try:
                pub = parsedate_to_datetime(it.findtext("pubDate")).astimezone(ET_TZ)
            except Exception:
                continue
            oldest = pub if oldest is None or pub < oldest else oldest
            if pub < cutoff:
                continue
            title = html.unescape((it.findtext("title") or "").strip())
            link = canonical_url(it.findtext("link") or "")
            cats = [c.text or "" for c in it.findall("category")]
            summary = strip_tags(it.findtext("description") or "")  # used ONLY for tagging, never saved
            if not title or not link:
                continue
            if not is_public_safety(title, " ".join(cats), link.rsplit("/", 2)[-2]):
                continue
            if outside_county(title, link):
                log.append(f"{src['id']}: dropped (outside Lapeer County): {title}")
                continue
            items.append({
                "headline": title,
                "source": src["name"],
                "date": pub.date().isoformat(),
                "date_basis": "published",
                "link": link,
                "town": tag_town(title, link, summary, default=COUNTYWIDE if src.get("lapeer_local") else None),
            })
        if oldest is not None and oldest < cutoff:
            break
    log.append(f"{src['id']}: {len(items)} public-safety items in window")
    return items


def fetch_revize_newslist(src: dict, cutoff: dt.datetime, log: list, today: dt.date) -> list[dict]:
    """City of Lapeer news list has no dates, so we track first-seen dates.
    First run records a baseline (nothing included), so old posts are never
    presented as this week's news. Date shown is labeled 'first listed'."""
    state_path = STATE_DIR / f"{src['id']}-seen.json"
    seen = json.loads(state_path.read_text()) if state_path.exists() else None
    try:
        page = fetch(src["url"]).decode("utf-8", "ignore")
    except Exception as e:
        log.append(f"{src['id']}: failed: {e}")
        return []
    found = {}
    for m in re.finditer(r'href="(news_detail_[^"]+\.php)"[^>]*>(.*?)</a>', page, re.S):
        text = re.sub(r"\s+", " ", strip_tags(m.group(2))).strip()
        if text and text.lower() != "read more":
            found.setdefault(urllib.parse.urljoin(src["url"], m.group(1)), text)
    items = []
    baseline = seen is None
    seen = seen or {}
    for link, title in found.items():
        if link not in seen:
            seen[link] = {"title": title, "first_seen": today.isoformat(), "baseline": baseline}
        first = dt.date.fromisoformat(seen[link]["first_seen"])
        if seen[link].get("baseline") or first < cutoff.date():
            continue
        if not is_public_safety(title) or outside_county(title, link):
            continue
        items.append({"headline": title, "source": src["name"], "date": first.isoformat(),
                      "date_basis": "first listed", "link": canonical_url(link),
                      "town": tag_town(title, default=src.get("default_town"))})
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(seen, indent=2))
    log.append(f"{src['id']}: {len(found)} listed, {len(items)} new public-safety items"
               + (" (first run: baseline recorded, none included)" if baseline else ""))
    return items


def collect(days: int = 7, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(ET_TZ)
    cutoff = now - dt.timedelta(days=days)
    log: list[str] = []
    raw: list[dict] = []
    for src in SOURCES:
        if not src.get("enabled"):
            continue
        if src["kind"] == "wp_rss":
            raw += fetch_wp_rss(src, cutoff, log)
        elif src["kind"] == "revize_newslist":
            raw += fetch_revize_newslist(src, cutoff, log, now.date())
    # dedupe by canonical link, then by normalized headline
    seen_links, seen_titles, items, held = set(), set(), [], []
    for it in sorted(raw, key=lambda x: x["date"], reverse=True):
        nt = norm_title(it["headline"])
        if it["link"] in seen_links or nt in seen_titles:
            continue
        seen_links.add(it["link"]); seen_titles.add(nt)
        flags = review_flags(it["headline"])
        (held if flags else items).append({**it, **({"review_reasons": flags} if flags else {})})
    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "window_start": cutoff.date().isoformat(),
        "window_end": now.date().isoformat(),
        "registry_enabled": REGISTRY_ENABLED,
        "sources_used": [s["name"] for s in SOURCES if s.get("enabled")],
        "fetch_log": log,
        "items": items,
        "held_for_review": held,
    }


def save_week(data: dict) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / f"{data['window_end']}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return path


# --- Subscribers ------------------------------------------------------------------
def truthy(v) -> bool:
    return str(v).strip().lower() in {"1", "true", "yes", "on", "checked", "y"}


def subscriber_towns(sub: dict) -> list[str]:
    towns = []
    blob = " ".join(str(sub.get(k, "")) for k in ("zip_or_town", "home_street"))
    for z, t in ZIP_TO_TOWN.items():
        if z in blob and t not in towns:
            towns.append(t)
    t = tag_town(str(sub.get("zip_or_town", "")), default="")
    if t and t not in towns:
        towns.append(t)
    for k in ("daycare_1", "daycare_2"):
        v = str(sub.get(k) or "")
        if not v:
            continue
        for z, tz in ZIP_TO_TOWN.items():
            if z in v and tz not in towns:
                towns.append(tz)
        t = tag_town(v, default="")
        if t and t not in towns:
            towns.append(t)
    return towns


def load_subscribers_from_netlify(site_id: str, token: str) -> list[dict]:
    """READ-ONLY pull of `weekly-digest` submissions via the Netlify API.
    Needs a Netlify personal access token (not created yet). Not used in preview.
      GET https://api.netlify.com/api/v1/sites/{site_id}/forms           -> find name == 'weekly-digest'
      GET https://api.netlify.com/api/v1/forms/{form_id}/submissions?per_page=100&page=N
    Each submission's fields are in submission['data']. Latest submission per email wins.
    """
    def get(url):
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            return json.loads(r.read())
    forms = get(f"https://api.netlify.com/api/v1/sites/{site_id}/forms")
    form = next(f for f in forms if f.get("name") == "weekly-digest")
    subs, page = {}, 1
    while True:
        batch = get(f"https://api.netlify.com/api/v1/forms/{form['id']}/submissions?per_page=100&page={page}")
        if not batch:
            break
        for s in batch:
            d = s.get("data", {})
            email = (d.get("email") or "").strip().lower()
            if email and (email not in subs or s.get("created_at", "") > subs[email]["_created_at"]):
                subs[email] = {**d, "email": email, "_created_at": s.get("created_at", "")}
        page += 1
    return list(subs.values())


def eligible(sub: dict) -> bool:
    return bool(sub.get("email")) and truthy(sub.get("consent")) and truthy(sub.get("include_crime"))


# --- Rendering ------------------------------------------------------------------------
def fmt_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return d.strftime("%b %-d, %Y")


def split_items(items: list[dict], towns: list[str]):
    near = [i for i in items if i["town"] in towns]
    rest = [i for i in items if i["town"] not in towns]
    return near, rest


def _item_html(it: dict) -> str:
    e = html.escape
    date_label = fmt_date(it["date"]) if it.get("date_basis") == "published" else f"first listed {fmt_date(it['date'])}"
    return f"""
<tr><td style="padding:0 0 14px 0;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid {LINE};border-radius:10px;background:#ffffff;">
    <tr><td style="padding:14px 16px;">
      <a href="{e(it['link'])}" style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:16px;line-height:22px;font-weight:600;color:{NAVY};text-decoration:none;">{e(it['headline'])}</a>
      <div style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:13px;line-height:19px;color:{TEAL_INK};font-weight:600;padding-top:4px;">&#9679; {e(it['town'])}</div>
      <div style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:13px;line-height:19px;color:{INK_3};padding-top:2px;">{e(it['source'])} &middot; {e(date_label)}</div>
      <div style="padding-top:10px;"><a href="{e(it['link'])}" style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:14px;font-weight:600;color:{TEAL};text-decoration:underline;">Read the full description &rarr;</a></div>
    </td></tr>
  </table>
</td></tr>"""


def _section_html(title: str, sub: str, items: list[dict], empty: str) -> str:
    e = html.escape
    rows = "".join(_item_html(i) for i in items) or f"""
<tr><td style="padding:0 0 14px 0;font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:14px;color:{INK_2};">{e(empty)}</td></tr>"""
    return f"""
<tr><td style="padding:22px 24px 6px 24px;">
  <div style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:19px;line-height:25px;font-weight:700;color:{NAVY};">{e(title)}</div>
  <div style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:13px;line-height:19px;color:{INK_3};padding:2px 0 12px 0;">{e(sub)}</div>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>
</td></tr>"""


def render_email(sub: dict, data: dict, preview_note: str | None = None) -> tuple[str, str, str]:
    e = html.escape
    towns = subscriber_towns(sub)
    near, rest = split_items(data["items"], towns)
    week = f"{fmt_date(data['window_start'])} – {fmt_date(data['window_end'])}"
    subject = f"Your SafeRadius Local weekly digest: {fmt_date(data['window_end'])}"
    town_label = ", ".join(towns) if towns else "Lapeer County"
    banner = ""
    if preview_note:
        banner = f"""<tr><td style="background:#fff7e8;border-bottom:1px solid #f1d9a6;padding:10px 24px;font-family:Arial,sans-serif;font-size:13px;line-height:18px;color:#6b4a05;"><strong>PREVIEW ONLY.</strong> {e(preview_note)}</td></tr>"""
    sections = ""
    if towns:
        sections += _section_html(f"Near you: {town_label}", "Public-safety news tagged to your home town and any daycare or school you added.",
                                  near, f"No public-safety news from our sources for {town_label} this week.")
    sections += _section_html("Around Lapeer County", "Everything else from our sources this week, newest first.",
                              rest if towns else data["items"], "No other public-safety news from our sources this week.")
    html_out = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(subject)}</title></head>
<body style="margin:0;padding:0;background:{BG};">
<div style="display:none;max-height:0;overflow:hidden;">This week's public-safety headlines for {e(town_label)}, with links to each full description.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{BG};">
<tr><td align="center" style="padding:16px 8px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid {LINE};">
{banner}
<tr><td style="padding:20px 24px 14px 24px;border-bottom:4px solid {TEAL};">
  <a href="{SITE_URL}" style="text-decoration:none;"><img src="{LOGO_URL}" width="200" alt="SafeRadius Local" style="display:block;width:200px;max-width:60%;height:auto;border:0;"></a>
</td></tr>
<tr><td style="background:{NAVY};padding:18px 24px;">
  <div style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:22px;line-height:28px;font-weight:700;color:#ffffff;">Your weekly digest</div>
  <div style="font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:14px;line-height:20px;color:#cfe9ee;padding-top:4px;">{e(week)} &middot; {e(town_label)}</div>
</td></tr>
<tr><td style="padding:16px 24px 0 24px;font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:14px;line-height:21px;color:{INK_2};">
  Here are this week's public-safety headlines from local news and official sources. Each one links to the original source, where you can read the full description.
</td></tr>
{sections}
<tr><td style="padding:6px 24px 20px 24px;font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:13px;line-height:19px;color:{INK_3};">
  Headlines and links belong to their publishers. SafeRadius Local doesn't write or edit these stories. For an emergency, call 911.
</td></tr>
<tr><td style="background:{TEAL_50};padding:18px 24px;font-family:Poppins,'Segoe UI',Arial,sans-serif;font-size:12px;line-height:18px;color:{INK_2};">
  You're getting this weekly digest because you signed up at <a href="{SITE_URL}" style="color:{TEAL_INK};">saferadiuslocal.com</a>.<br>
  <a href="{{{{MANAGE_URL}}}}" style="color:{TEAL_INK};font-weight:600;">Manage your digest</a> &nbsp;&middot;&nbsp; <a href="{{{{UNSUBSCRIBE_URL}}}}" style="color:{TEAL_INK};font-weight:600;">Unsubscribe</a><br>
  SafeRadius Local &middot; {{{{MAILING_ADDRESS}}}}
</td></tr>
</table></td></tr></table></body></html>"""

    lines = []
    if preview_note:
        lines += [f"PREVIEW ONLY. {preview_note}", ""]
    lines += ["SafeRadius Local: your weekly digest", f"{week} | {town_label}", "",
              "This week's public-safety headlines from local news and official sources.",
              "Each one links to the original source, where you can read the full description.", ""]

    def txt_section(title, its, empty):
        out = [title.upper(), "-" * len(title)]
        if not its:
            out.append(empty)
        for it in its:
            date_label = fmt_date(it["date"]) if it.get("date_basis") == "published" else f"first listed {fmt_date(it['date'])}"
            out += [it["headline"], f"  {it['town']}", f"  {it['source']} | {date_label}",
                    f"  Read the full description: {it['link']}", ""]
        return out + [""]
    if towns:
        lines += txt_section(f"Near you: {town_label}", near, f"No public-safety news from our sources for {town_label} this week.")
    lines += txt_section("Around Lapeer County", rest if towns else data["items"], "No other public-safety news from our sources this week.")
    lines += ["Headlines and links belong to their publishers. SafeRadius Local doesn't write or edit these stories.",
              "For an emergency, call 911.", "",
              "You're getting this weekly digest because you signed up at saferadiuslocal.com.",
              "Manage your digest: {{MANAGE_URL}}", "Unsubscribe: {{UNSUBSCRIBE_URL}}",
              "SafeRadius Local | {{MAILING_ADDRESS}}"]
    return subject, html_out, "\n".join(lines)


# --- Sending (stub) -------------------------------------------------------------------
def send_email(to: str, subject: str, html_body: str, text_body: str) -> None:
    # Email provider is TBD (Aaron to choose, e.g. Brevo or Resend). Do NOT send from a
    # personal Gmail in bulk. Before enabling: fill {{UNSUBSCRIBE_URL}}, {{MANAGE_URL}}
    # (one-click List-Unsubscribe header too) and {{MAILING_ADDRESS}} (CAN-SPAM).
    raise NotImplementedError("Sending is not built. Email provider TBD (Aaron to choose).")


# --- CLI ------------------------------------------------------------------------------------
SAMPLE_SUBSCRIBER = {   # EXAMPLE DATA ONLY - not a real person or sign-up
    "email": "example@example.com",
    "home_street": "",
    "zip_or_town": "48446",
    "home_lat": "", "home_lng": "",
    "radius_miles": "1",
    "daycare_1": "Example daycare, Imlay City, MI 48444",
    "daycare_2": "",
    "include_registry": "on",
    "include_crime": "on",
    "consent": "on",
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--preview", action="store_true", help="render a sample-subscriber preview to digest/preview/")
    ap.add_argument("--fetch-only", action="store_true")
    ap.add_argument("--data", help="render from an existing data JSON instead of fetching")
    ap.add_argument("--subscribers", help="JSON list of weekly-digest submissions")
    ap.add_argument("--out", default=str(HERE / "outbox"), help="where per-subscriber renders go (never sent)")
    a = ap.parse_args(argv)

    if a.data:
        data = json.loads(Path(a.data).read_text())
    else:
        data = collect(a.days)
        path = save_week(data)
        print(f"Saved {len(data['items'])} items ({len(data['held_for_review'])} held for review) -> {path}")
        for line in data["fetch_log"]:
            print("  ", line)
    if a.fetch_only:
        return 0

    if a.preview:
        PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
        note = ("Sample subscriber with EXAMPLE data (home ZIP 48446 Lapeer, example daycare in Imlay City). "
                "Headlines below are REAL items fetched this week. Footer placeholders are not filled in.")
        subject, h, t = render_email(SAMPLE_SUBSCRIBER, data, preview_note=note)
        (PREVIEW_DIR / "sample-digest.html").write_text(h)
        (PREVIEW_DIR / "sample-digest.txt").write_text(f"Subject: {subject}\n\n{t}")
        print(f"Preview written: {PREVIEW_DIR/'sample-digest.html'}")

    if a.subscribers:
        subs = json.loads(Path(a.subscribers).read_text())
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        n = 0
        for s in subs:
            if not eligible(s):
                continue
            subject, h, t = render_email(s, data)
            safe = re.sub(r"[^a-z0-9]+", "_", s["email"].lower())
            (out / f"{safe}.html").write_text(h)
            (out / f"{safe}.txt").write_text(f"Subject: {subject}\n\n{t}")
            n += 1
        print(f"Rendered {n} subscriber emails to {out} (NOT sent).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
