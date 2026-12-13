# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "requests>=2.32",
#   "beautifulsoup4>=4.12",
#   "lxml>=5.0",
#   "lxml_html_clean>=0.4",
#   "readability-lxml>=0.8.1",
#   "markdownify>=0.13",
#   "playwright>=1.48",
#   "anthropic>=0.70",
# ]
# ///
"""
Download jobs: read a CSV with links to job ads and write one Markdown file per job,
named "Jobtitel - Firma.md", with the whole ad text copied verbatim.

Same logic as https://download-jobs.vercel.app:
  - LinkedIn: the public guest view (no login needed)
  - Jobnet:   the ad data embedded in the page
  - Jobindex: follows the link on to the full ad
  - Others:   JSON-LD JobPosting or Readability; headless Chrome when the page needs JavaScript

Usage:
  uv run download_jobs.py liste.csv [--out MAPPE] [--parallel 3] [--limit N]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html as htmllib
import json
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs

import warnings

import requests
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
from markdownify import markdownify
from readability import Document

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
HEADERS = {"user-agent": UA, "accept-language": "da-DK,da;q=0.9,en;q=0.8"}

# ---------------------------------------------------------------- links


def linkedin_id(u) -> str | None:
    if not re.search(r"(^|\.)linkedin\.com$", u.hostname or "", re.I):
        return None
    m = re.search(r"/jobs/view/(?:[^/]*-)?(\d{6,})", u.path) or re.search(r"/jobPosting/(\d{6,})", u.path)
    if m:
        return m.group(1)
    cur = parse_qs(u.query).get("currentJobId", [None])[0]
    return cur if cur and re.fullmatch(r"\d{6,}", cur) else None


def jobnet_id(u) -> str | None:
    if not re.search(r"(^|\.)jobnet\.dk$", u.hostname or "", re.I):
        return None
    m = re.search(r"/find-job/([0-9a-f-]{36})", u.path, re.I)
    return m.group(1) if m else None


def skip_reason(u) -> str | None:
    host = u.hostname or ""
    q = parse_qs(u.query)
    if re.search(r"(^|\.)jobnet\.dk$", host, re.I) and "searchString" in q:
        return "Jobnet-søgning, ikke en annonce"
    if re.search(r"(^|\.)linkedin\.com$", host, re.I) and not linkedin_id(u):
        return "LinkedIn-link uden job-ID"
    path = u.path.rstrip("/")
    if path == "" and not any(not re.match(r"^(locale|lang|utm_.*)$", k, re.I) for k in q):
        return "Forside, ikke en annonce"
    if re.fullmatch(r"(/[^/]+)?/(karriere|career|careers|jobs?|job-i-[a-z-]+|ledige-stillinger|stillinger|om-os)", path, re.I) and not u.query:
        return "Oversigt over job, ikke en enkelt annonce"
    return None


PORTALS = re.compile(r"(^|\.)(jobindex\.dk|it-jobbank\.dk|jobnet\.dk|linkedin\.com|jobbank\.dk|thehub\.io)$", re.I)


def rank(u) -> int:
    if jobnet_id(u):
        return 2
    if linkedin_id(u):
        return 3
    if PORTALS.search(u.hostname or ""):
        return 1
    return 0  # the employer's own page


@dataclass
class JobInput:
    nr: int
    alle_links: list[str]
    kandidater: list[str]
    sprunget_over: list[tuple[str, str]]


def read_inputs(path: Path) -> list[JobInput]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t") if ("," in text or ";" in text or "\t" in text) else csv.excel
    out: list[JobInput] = []
    for row in csv.reader(text.splitlines(), dialect):
        links = [c.strip() for c in row if re.match(r"^https?://", c.strip(), re.I)]
        if not links:
            continue
        seen, ok, skipped = set(), [], []
        for i, raw in enumerate(links):
            u = urlparse(raw)
            li = linkedin_id(u)
            key = f"li:{li}" if li else raw
            if key in seen:
                continue
            seen.add(key)
            why = skip_reason(u)
            if why:
                skipped.append((raw, why))
            else:
                ok.append((rank(u), i, raw))
        ok.sort()
        out.append(JobInput(len(out) + 1, links, [x[2] for x in ok], skipped))
    return out


# ---------------------------------------------------------------- extraction

KEEP = {"p", "br", "ul", "ol", "li", "strong", "b", "em", "i", "u", "h1", "h2", "h3", "h4", "h5", "h6",
        "a", "table", "thead", "tbody", "tr", "td", "th", "blockquote", "div", "span", "section", "hr", "pre", "code"}
DROP = "script,style,noscript,iframe,svg,img,picture,video,form,button,input,select,template"


def clean_html(fragment: str, base: str | None = None) -> str:
    soup = BeautifulSoup(fragment, "lxml")
    for el in soup.select(DROP):
        el.decompose()
    for el in soup.find_all(True):
        href = el.get("href")
        el.attrs = {}
        if el.name == "a" and href:
            el["href"] = urljoin(base or "", href)
        if el.name not in KEEP and el.name not in ("html", "body"):
            el.name = "div" if el.name in ("article", "main", "header", "footer", "aside", "nav") else "span"
    body = soup.body or soup
    return "".join(str(c) for c in body.contents).strip()


def text_of(fragment: str) -> str:
    soup = BeautifulSoup(fragment, "lxml")
    t = soup.get_text("\n")
    t = re.sub(r"[ \t ]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n\n", t)
    return t.strip()


def _flat(x):
    if isinstance(x, list):
        for i in x:
            yield from _flat(i)
    elif isinstance(x, dict):
        yield x
        if "@graph" in x:
            yield from _flat(x["@graph"])


def jsonld_job(soup: BeautifulSoup) -> dict | None:
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            for item in _flat(json.loads(s.string or s.get_text() or "")):
                t = item.get("@type")
                if t == "JobPosting" or (isinstance(t, list) and "JobPosting" in t):
                    return item
        except Exception:
            continue
    return None


def s(x) -> str | None:
    if isinstance(x, str):
        return x.strip() or None
    if isinstance(x, list):
        return ", ".join(filter(None, (s(i) for i in x))) or None
    if isinstance(x, dict):
        return s(x.get("name")) or s(x.get("addressLocality")) or s(x.get("address"))
    return None


MONTHS = "januar|februar|marts|april|maj|juni|juli|august|september|oktober|november|december|january|february|march|may|june|july|october"
DEADLINE = re.compile(
    rf"(ansøgningsfrist|frist|deadline|søg senest|apply by|application deadline|senest)[^\n]{{0,40}}?"
    rf"(\d{{1,2}}\.?\s*(?:{MONTHS})\.?\s*\d{{0,4}}|\d{{1,2}}[./-]\d{{1,2}}[./-]\d{{2,4}}|asap|hurtigst muligt|løbende)",
    re.I,
)


def find_deadline(text: str) -> str | None:
    m = DEADLINE.search(text)
    return re.sub(r"\s+", " ", m.group(0)).strip() if m else None


BLOCKERS = [
    re.compile(r"sign in to view|log ind for at se|join linkedin|authwall", re.I),
    re.compile(r"this job (is )?no longer available|stillingen er (ikke længere|lukket|ikke online)|annoncen er udløbet|job (has )?expired|no longer accepting applications", re.I),
    re.compile(r"page not found|siden blev ikke fundet|404 not found", re.I),
    re.compile(r"verify you are human|are you a robot|captcha|access denied|midlertidigt begrænset adgang", re.I),
]
PORTAL_NAMES = re.compile(r"jobindex|jobnet|linkedin|talentech|hr-manager|emply|workday|smartrecruiters|teamtailor|the hub|it-jobbank|greenhouse|successfactors|jobbank", re.I)


def judge(text: str) -> tuple[str, str | None]:
    if re.search(r"midlertidigt begrænset adgang", text[:500], re.I):
        return "fejl", "Siden blokerer (Jobindex/it-jobbank) – prøv igen senere eller åbn linket selv"
    hit = next((r for r in BLOCKERS if r.search(text[:3000])), None)
    if len(text) < 300:
        return "fejl", (f'Siden siger: "{hit.search(text).group(0)}"' if hit else "Ingen jobtekst fundet")
    if hit and len(text) < 1500:
        return "ufuldstaendig", f'Siden siger: "{hit.search(text).group(0)}"'
    if len(text) < 800:
        return "ufuldstaendig", "Meget kort tekst"
    if re.search(r"\b(show more|vis mere|læs mere|see more)\s*$", text, re.I):
        return "ufuldstaendig", "Teksten ser afkortet ud"
    return "ok", None


@dataclass
class Extracted:
    meta: dict
    html: str
    text: str
    status: str
    note: str | None = None
    url: str = ""
    metode: str = ""
    page_html: str = ""  # the page the text came from, kept for the AI check


def visible_text(page_html: str) -> str:
    """Everything a reader sees on the page: menus and cookie text included, scripts excluded."""
    soup = BeautifulSoup(page_html, "lxml")
    for el in soup.select("script, style, noscript, template, svg"):
        el.decompose()
    t = re.sub(r"[ \t ]+", " ", soup.get_text("\n"))
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def _decode_if_escaped(x: str) -> str:
    return htmllib.unescape(x) if re.search(r"&lt;/?[a-z]", x, re.I) else x


NOISE = re.compile(r"cookie|consent|cybot|onetrust|gdpr|usercentrics|coi-banner|cc-window|privacy-banner", re.I)


def strip_noise(page_html: str) -> str:
    """Removes cookie banners, menus and footers so Readability finds the ad, not the consent text."""
    soup = BeautifulSoup(page_html, "lxml")
    for el in soup.select("nav, footer, header, [role=dialog], [aria-modal=true]"):
        el.decompose()
    for el in soup.find_all(True):
        if el.decomposed or not el.attrs or el.name in ("html", "body"):
            continue
        ident = f"{el.get('id') or ''} {' '.join(el.get('class') or [])}"
        if NOISE.search(ident):
            el.decompose()
    return str(soup)


def extract_from_page(page_html: str, url: str) -> Extracted:
    soup = BeautifulSoup(page_html, "lxml")
    ld = jsonld_job(soup)
    ld_html = clean_html(_decode_if_escaped(ld["description"]), url) if ld and isinstance(ld.get("description"), str) else ""
    ld_text = text_of(ld_html) if ld_html else ""

    rd_html = rd_text = ""
    rd_title = None
    quiet = strip_noise(page_html)
    try:
        doc = Document(quiet)
        rd_html = clean_html(doc.summary(html_partial=True), url)
        rd_text = text_of(rd_html)
        rd_title = doc.short_title()
    except Exception:
        pass

    # readability-lxml sometimes keeps only a fragment. Then the page's main area
    # (menus and cookie banners already removed) is the safer choice.
    if len(rd_text) < 1500:
        qs = BeautifulSoup(quiet, "lxml")
        areas = qs.find_all(["main", "article"]) or [qs.body or qs]
        area = max(areas, key=lambda a: len(a.get_text(" ", strip=True)))
        area_html = clean_html(area.decode_contents(), url)
        area_text = text_of(area_html)
        if len(area_text) > max(len(rd_text) * 1.5, 300):
            rd_html, rd_text = area_html, area_text

    use_ld = bool(ld_text) and len(ld_text) >= len(rd_text) * 0.8
    html_ = ld_html if use_ld else (rd_html or ld_html)
    text = ld_text if use_ld else (rd_text or ld_text)

    def og(p):
        m = soup.find("meta", property=p)
        return (m.get("content") or "").strip() or None if m else None

    h1 = next(
        (t for t in (re.sub(r"\s+", " ", h.get_text()).strip() for h in soup.find_all("h1"))
         if 3 < len(t) < 160 and not re.search(r"karriere|career|ledige stillinger|job i |^(contact|kontakt|menu|søg|search|log ind|login)$", t, re.I)),
        None,
    )
    site = og("og:site_name")
    title = s(ld.get("title")) if ld else None
    title = title or h1 or og("og:title") or rd_title or (soup.title.get_text().strip() if soup.title else None)
    if title:
        title = re.sub(r"^(jobannonce|karrieremuligheder|job)\s*:\s*", "", title, flags=re.I)
    loc = ld.get("jobLocation") if ld else None
    if isinstance(loc, list):
        loc = loc[0] if loc else None
    meta = {
        "titel": title,
        "firma": (s(ld.get("hiringOrganization")) if ld else None) or (site if site and not PORTAL_NAMES.search(site) else None),
        "lokation": s(loc.get("address") if isinstance(loc, dict) else loc),
        "ansoegningsfrist": s(ld.get("validThrough")) if ld else None,
        "publiceret": s(ld.get("datePosted")) if ld else None,
        "ansaettelsestype": s(ld.get("employmentType")) if ld else None,
        "frist_tekst": find_deadline(text),
    }
    page_title = soup.title.get_text().strip() if soup.title else ""
    if re.search(r"\b404\b|not found|ikke fundet|findes ikke", page_title, re.I):
        status, note = "fejl", f'Siden findes ikke: "{page_title}"'
    else:
        status, note = judge(text)
    return Extracted(meta, html_, text, status, note)


def extract_linkedin(page_html: str, url: str) -> Extracted:
    soup = BeautifulSoup(page_html, "lxml")

    def q(sel):
        el = soup.select_one(sel)
        return re.sub(r"\s+", " ", el.get_text()).strip() or None if el else None

    desc = soup.select_one(".show-more-less-html__markup") or soup.select_one(".description__text")
    html_ = clean_html(desc.decode_contents() if desc else "", url)
    text = re.sub(r"\s*Show (more|less)\s*", " ", text_of(html_)).strip()
    kriterier = {}
    for li in soup.select(".description__job-criteria-item"):
        k = li.select_one(".description__job-criteria-subheader")
        v = li.select_one(".description__job-criteria-text")
        if k and v:
            kriterier[k.get_text().strip()] = v.get_text().strip()
    meta = {
        "titel": q(".top-card-layout__title") or q(".topcard__title"),
        "firma": q(".topcard__org-name-link") or q(".topcard__flavor"),
        "lokation": q(".topcard__flavor--bullet"),
        "publiceret": q(".posted-time-ago__text"),
        "ansaettelsestype": kriterier.get("Employment type") or kriterier.get("Ansættelsestype"),
        "kriterier": kriterier or None,
        "frist_tekst": find_deadline(text),
    }
    status, note = judge(text)
    return Extracted(meta, html_, text, status, note)


def extract_jobnet(page_html: str, url: str) -> Extracted | None:
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page_html, re.S)
    if not m:
        return None
    data = json.loads(m.group(1))
    queries = (((data.get("props") or {}).get("pageProps") or {}).get("dehydratedState") or {}).get("queries") or []
    ad = next((q["state"]["data"] for q in queries if "JobAdDetails" in (q.get("queryKey") or [])), None)
    if not ad or not isinstance(ad.get("body"), str):
        return None
    job, app, emp = ad.get("job") or {}, ad.get("application") or {}, ad.get("employer") or {}
    addr = job.get("address") or {}
    html_ = clean_html(ad["body"], url)
    text = text_of(html_)
    contacts = "; ".join(
        " ".join(str(c.get(k)) for k in ("firstNames", "lastName", "title", "email", "phoneNumber") if c.get(k))
        for c in app.get("contactPersons") or []
    )
    meta = {
        "titel": s(ad.get("title")),
        "firma": s(emp.get("name")),
        "lokation": " ".join(str(x) for x in (addr.get("postalCode"), addr.get("city")) if x) or None,
        "ansoegningsfrist": s(app.get("deadlineDate")),
        "publiceret": s(ad.get("publicationDateTime")),
        "ansaettelsestype": s(job.get("type")),
        "kriterier": {"Kontaktpersoner": contacts} if contacts else None,
        "frist_tekst": find_deadline(text),
    }
    status, note = judge(text)
    return Extracted(meta, html_, text, status, note)


# ---------------------------------------------------------------- fetching

_local = threading.local()


def http() -> requests.Session:
    if not hasattr(_local, "session"):
        _local.session = requests.Session()
        _local.session.headers.update(HEADERS)
    return _local.session


def get(url: str):
    return http().get(url, timeout=20, allow_redirects=True)


class Browser:
    """One headless Chrome per thread, started only when a page needs JavaScript."""

    def __init__(self):
        self.pw = self.browser = None

    def render(self, url: str) -> tuple[str, str]:
        if not self.browser:
            from playwright.sync_api import sync_playwright

            self.pw = sync_playwright().start()
            try:
                self.browser = self.pw.chromium.launch(channel="chrome", headless=True)
            except Exception:
                self.browser = self.pw.chromium.launch(headless=True)  # needs: uv run playwright install chromium
        ctx = self.browser.new_context(user_agent=UA, locale="da-DK")
        ctx.route("**/*", lambda r: r.abort() if r.request.resource_type in ("image", "media", "font") else r.continue_())
        page = ctx.new_page()
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=35000)
            try:
                page.wait_for_load_state("networkidle", timeout=12000)
            except Exception:
                pass
            expand = r"^\s*(vis mere|vis hele|læs mere|se mere|show more|see more|read more|view more|expand|udvid)\b"
            for frame in page.frames:
                try:
                    n = frame.evaluate(
                        """(src) => { const re = new RegExp(src, 'i'); let n = 0;
                        document.querySelectorAll('button, [role=button], summary, [aria-expanded=false]').forEach(el => {
                          if (el.tagName === 'A' && el.href && !el.href.includes('#')) return;
                          if (re.test(el.innerText || el.getAttribute('aria-label') || '')) { el.click(); n++; } });
                        document.querySelectorAll('details:not([open])').forEach(d => d.setAttribute('open', ''));
                        return n; }""",
                        expand,
                    )
                    if n:
                        page.wait_for_timeout(1200)
                except Exception:
                    pass
            best, best_len = page.content(), 0
            for frame in page.frames:
                try:
                    ln = frame.evaluate("() => document.body ? document.body.innerText.length : 0")
                    if ln > best_len:
                        best, best_len = frame.content(), ln
                except Exception:
                    pass
            return page.url, best
        finally:
            ctx.close()

    def close(self):
        if self.browser:
            self.browser.close()
        if self.pw:
            self.pw.stop()


def browser() -> Browser:
    if not hasattr(_local, "browser"):
        _local.browser = Browser()
        _all_browsers.append(_local.browser)
    return _local.browser


_all_browsers: list[Browser] = []


def try_linkedin(job_id: str) -> Extracted:
    api = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"
    view = f"https://www.linkedin.com/jobs/view/{job_id}/"
    # LinkedIn answers 429 when called too fast: wait and retry before trying the browser.
    for wait in (0, 3, 7, 15, 25):
        if wait:
            time.sleep(wait + random.random() * 2)
        r = get(api)
        if r.status_code == 200:
            e = extract_linkedin(r.text, view)
            e.url, e.metode, e.page_html = view, "linkedin-guest", r.text
            return e
        if r.status_code != 429:
            break
    final, page = browser().render(view)
    e = extract_linkedin(page, view)
    if len(e.text) <= 300:
        e = extract_from_page(page, view)
    e.url, e.metode, e.page_html = view, "linkedin-browser", page
    return e


def try_jobnet(url: str) -> Extracted:
    e = extract_jobnet(get(url).text, url)
    if not e:
        final, page = browser().render(url)
        e = extract_from_page(page, final)
        e.metode, e.page_html = "browser", page
    else:
        # The ad body is embedded as data, so the "page" to compare against is that body.
        e.metode, e.page_html = "jobnet", f"<h1>{htmllib.escape(e.meta.get('titel') or '')}</h1>{e.html}"
    e.url = url
    return e


def try_generic(url: str) -> Extracted:
    try:
        r = get(url)
    except Exception:
        r = None
    if r is not None and r.status_code in (404, 410):
        raise RuntimeError(f"Siden findes ikke længere (HTTP {r.status_code})")
    if r is not None and r.status_code < 400:
        e = extract_from_page(r.text, r.url)
        if e.status == "ok" and len(e.text) > 1500:
            e.url, e.metode, e.page_html = r.url, "http", r.text
            return e
    final, page = browser().render(url)
    e = extract_from_page(page, final)
    e.url, e.metode, e.page_html = final, "browser", page
    return e


def jobindex_target(url: str) -> str | None:
    """Jobindex often shows only a teaser; its /c?t=<id> link redirects to the full ad."""
    u = urlparse(url)
    if not re.search(r"(^|\.)(jobindex|it-jobbank)\.dk$", u.hostname or "", re.I):
        return None
    m = re.search(r"/(?:vis-job|jobannonce)/([a-z]\d+)", u.path, re.I)
    if not m:
        return None
    try:
        r = http().get(f"https://{u.hostname}/c?t={m.group(1)}&ctx=w", allow_redirects=False, timeout=15)
    except Exception:
        return None
    loc = r.headers.get("location")
    if not loc:
        return None
    target = urljoin(url, loc)
    return None if urlparse(target).path == u.path else target


SCORE = {"ok": 2, "ufuldstaendig": 1, "fejl": 0}


@dataclass
class Result:
    inp: JobInput
    best: Extracted | None = None
    forsoeg: list[dict] = field(default_factory=list)
    hentet: str = ""
    tjek: dict | None = None  # result of the optional AI check

    @property
    def komplet(self) -> bool:
        ok = bool(self.best) and self.best.status == "ok"
        return ok and (self.tjek is None or self.tjek.get("resultat") in ("komplet", "fejl"))


def fetch_job(inp: JobInput) -> Result:
    res = Result(inp, hentet=dt.date.today().isoformat())
    queue, done = list(inp.kandidater[:4]), set()
    i = 0
    while i < len(queue) and i < 6:
        url = queue[i]
        i += 1
        if url in done:
            continue
        done.add(url)
        try:
            u = urlparse(url)
            li = linkedin_id(u)
            e = try_linkedin(li) if li else try_jobnet(url) if jobnet_id(u) else try_generic(url)
        except Exception as ex:
            res.forsoeg.append({"url": url, "status": "fejl", "note": str(ex)[:200]})
            continue
        res.forsoeg.append({"url": url, "metode": e.metode, "status": e.status, "note": e.note, "tegn": len(e.text)})
        b = res.best
        if not b or SCORE[e.status] > SCORE[b.status] or (e.status == b.status and len(e.text) > len(b.text)):
            res.best = e
        if e.status == "ok":
            break
        nxt = jobindex_target(url)
        if nxt and nxt not in done:
            queue.insert(i, nxt)
    borrow_meta(res, [u for u in inp.kandidater if u not in done])
    return res


GENERIC_TITLE = re.compile(r"^(apply|ansøg|ansøgning|job|jobs|karriere|careers?|stilling|position|home|forside)$", re.I)


def borrow_meta(res: Result, others: list[str]) -> None:
    """The ad text stays from the best source; a missing company or a generic title is taken from another link."""
    b = res.best
    if not b or b.status != "ok":
        return
    need_title = not b.meta.get("titel") or GENERIC_TITLE.match(b.meta["titel"].strip())
    if not (need_title or not b.meta.get("firma")):
        return
    for url in others[:1]:
        try:
            u = urlparse(url)
            li = linkedin_id(u)
            e = try_linkedin(li) if li else try_jobnet(url) if jobnet_id(u) else try_generic(url)
        except Exception:
            continue
        if need_title and e.meta.get("titel") and not GENERIC_TITLE.match(e.meta["titel"].strip()):
            b.meta["titel"] = e.meta["titel"]
        if not b.meta.get("firma") and e.meta.get("firma"):
            b.meta["firma"] = e.meta["firma"]


# ---------------------------------------------------------------- markdown


def fmt_date(x: str | None) -> str | None:
    if x and re.match(r"^\d{4}-\d{2}-\d{2}", x):
        return x[:10]
    return x


def clean_name(x: str | None) -> str:
    x = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", x or "")
    return re.sub(r"\s+", " ", x).strip().rstrip(". ")


def file_name(e: Extracted) -> str:
    titel = clean_name(e.meta.get("titel"))[:90] or "Ukendt job"
    firma = clean_name(e.meta.get("firma"))[:50]
    return f"{titel} - {firma}.md" if firma else f"{titel}.md"


def body_markdown(e: Extracted) -> str:
    return markdownify(e.html or "", heading_style="ATX", bullets="-").strip() or e.text


def to_markdown(res: Result) -> str:
    e, m = res.best, res.best.meta
    y = lambda v: json.dumps(v, ensure_ascii=False)
    t = res.tjek
    check_lines = (
        [
            f"ai_tjek: {y(t.get('resultat'))}",
            f"ai_note: {y(t.get('note'))}",
            *([f"ai_mangler: {y(t['mangler'])}"] if t.get("mangler") else []),
            *([f"ai_overskydende: {y(t['overskydende'])}"] if t.get("overskydende") else []),
        ]
        if t
        else []
    )
    lines = [
        "---",
        f"titel: {y(m.get('titel'))}",
        f"firma: {y(m.get('firma'))}",
        f"lokation: {y(m.get('lokation'))}",
        f"ansoegningsfrist: {y(fmt_date(m.get('ansoegningsfrist')) or m.get('frist_tekst'))}",
        f"publiceret: {y(fmt_date(m.get('publiceret')))}",
        f"ansaettelsestype: {y(m.get('ansaettelsestype'))}",
        *[f"{y(k)}: {y(v)}" for k, v in (m.get("kriterier") or {}).items()],
        f"kilde: {y(e.url)}",
        f"andre_links: {y([l for l in res.inp.alle_links if l != e.url])}",
        f"hentet: {y(res.hentet)}",
        f"komplet: {'true' if res.komplet else 'false'}",
        *check_lines,
        "---",
        "",
        f"# {m.get('titel') or 'Ukendt job'}" + (f" – {m['firma']}" if m.get("firma") else ""),
        "",
        body_markdown(e),
        "",
    ]
    md = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", md)


def already_done(out: Path) -> set[str]:
    """Links already saved as complete in an earlier run, so a rerun only retries the rest."""
    urls: set[str] = set()
    for f in out.glob("*.md"):
        if f.name.startswith("_"):
            continue
        head = f.read_text(encoding="utf-8", errors="replace").split("\n---", 1)[0]
        if "komplet: true" not in head:
            continue
        for key in ("kilde", "andre_links"):
            m = re.search(rf"^{key}: (.*)$", head, re.M)
            if m:
                try:
                    v = json.loads(m.group(1))
                    urls.update(v if isinstance(v, list) else [v])
                except Exception:
                    pass
    return urls


# ---------------------------------------------------------------- AI check (optional, --tjek)

CHECK_MODEL = "claude-sonnet-5-5"
PRICE_IN, PRICE_OUT = 2.00, 10.00  # USD per million tokens for the check model

CHECK_PROMPT = """You check a job-ad scraper. You get two texts:
<side>: all visible text from the web page the ad was taken from. It also contains menus, cookie
notices, footers, links to other jobs and similar page furniture.
<udtræk>: the Markdown file the scraper saved for the ad.

Judge only whether the extract holds the WHOLE job ad from the page, copied faithfully. Do not
rewrite or summarise anything.
- Part of the ad: the title, the introduction, tasks, requirements, what is offered, the company
  description, salary and terms, how to apply, the deadline and contact people.
- Not part of the ad: menus, cookie text, footers, other jobs, share buttons and login prompts.
  They must not count as missing.
- Differences in formatting, whitespace, bullet characters or Markdown markup are not missing text.
- Something is missing when a sentence, a paragraph or a list item from the ad appears on the page
  but not in the extract.
- overskydende lists page furniture that the extract DOES contain (for example "menu øverst",
  "cookie-tekst", "footer med links"). It does not change resultat; an extract with extra text but
  nothing missing is still "komplet".
- If the page is not a job ad at all (expired, removed, login wall, error page or cookie page),
  set resultat to "ikke_en_jobannonce".

Write mangler, overskydende and note in Danish. Keep each item short, and quote the first words of
missing text so a person can find it. titel and firma are the job title and the hiring company
exactly as the page states them, or "" when the page does not say."""

CHECK_SCHEMA = {
    "type": "object",
    "properties": {
        "resultat": {"type": "string", "enum": ["komplet", "mangler_tekst", "ikke_en_jobannonce"]},
        "mangler": {"type": "array", "items": {"type": "string"}},
        "overskydende": {"type": "array", "items": {"type": "string"}},
        "titel": {"type": "string"},
        "firma": {"type": "string"},
        "note": {"type": "string"},
    },
    "required": ["resultat", "mangler", "overskydende", "titel", "firma", "note"],
    "additionalProperties": False,
}

_usage = {"in": 0, "out": 0}
_usage_lock = threading.Lock()


def ai_check(client, e: Extracted, body_md: str) -> dict:
    """Asks the model whether the saved Markdown holds the whole ad. Never changes the text."""
    import anthropic

    page = visible_text(e.page_html) if e.page_html else ""
    if not page:
        return {"resultat": "fejl", "note": "Ingen sidetekst at sammenligne med"}
    try:
        msg = client.beta.messages.create(
            model=CHECK_MODEL,
            max_tokens=8000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=CHECK_PROMPT,
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": CHECK_SCHEMA}},
            messages=[{"role": "user", "content": f"<side>\n{page}\n</side>\n\n<udtræk>\n{body_md}\n</udtræk>"}],
        )
    except anthropic.AuthenticationError:
        raise
    except anthropic.APIStatusError as ex:
        return {"resultat": "fejl", "note": f"AI-tjek fejlede (HTTP {ex.status_code})"}
    except anthropic.APIConnectionError:
        return {"resultat": "fejl", "note": "AI-tjek fejlede (ingen forbindelse)"}
    with _usage_lock:
        _usage["in"] += msg.usage.input_tokens
        _usage["out"] += msg.usage.output_tokens
    if msg.stop_reason == "refusal":
        return {"resultat": "fejl", "note": "AI-tjekket blev afvist af modellen"}
    if msg.stop_reason == "max_tokens":
        return {"resultat": "fejl", "note": "AI-tjekket blev afbrudt (for langt svar)"}
    text = next((b.text for b in msg.content if b.type == "text"), "")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"resultat": "fejl", "note": "AI-tjekket gav et ugyldigt svar"}


def apply_check(res: Result, check: dict) -> None:
    """Fills a missing or generic title/company from the check. The ad text itself is never touched."""
    res.tjek = check
    m = res.best.meta
    if check.get("titel") and (not m.get("titel") or GENERIC_TITLE.match(m["titel"].strip())):
        m["titel"] = check["titel"]
    if check.get("firma") and not m.get("firma"):
        m["firma"] = check["firma"]


# ---------------------------------------------------------------- main


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Hent jobannoncer fra en CSV og gem hver som 'Jobtitel - Firma.md'.")
    ap.add_argument("csv", type=Path, help="CSV med links (alle celler der starter med http bruges)")
    ap.add_argument("--out", type=Path, help="Mappe til .md-filerne (standard: jobs-ÅÅÅÅ-MM-DD ved siden af CSV'en)")
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--tjek", action="store_true",
                    help=f"Lad {CHECK_MODEL} tjekke, at hver fil indeholder hele annoncen (kræver ANTHROPIC_API_KEY, koster ca. 0,03 USD pr. job)")
    args = ap.parse_args()

    if not args.csv.exists():
        print(f"Findes ikke: {args.csv}", file=sys.stderr)
        return 2
    client = None
    if args.tjek:
        import anthropic

        try:
            client = anthropic.Anthropic()
        except anthropic.AnthropicError as ex:
            print(f"--tjek kræver adgang til Claude API: sæt ANTHROPIC_API_KEY. ({ex})", file=sys.stderr)
            return 2
    out = args.out or args.csv.resolve().parent / f"jobs-{dt.date.today().isoformat()}"
    out.mkdir(parents=True, exist_ok=True)

    inputs = read_inputs(args.csv)
    if args.limit:
        inputs = inputs[: args.limit]
    done = already_done(out)
    todo = [i for i in inputs if not (set(i.alle_links) & done)]
    print(f"{len(inputs)} job i {args.csv.name}. {len(inputs) - len(todo)} er allerede hentet. Gemmer i {out}")

    results: list[Result] = []
    failed_inputs = [i for i in todo if not i.kandidater]
    lock = threading.Lock()
    used = {f.name.lower() for f in out.glob("*.md")}

    def save(res: Result):
        name = file_name(res.best)
        with lock:
            base, n = name[:-3], 1
            while name.lower() in used:
                existing = out / name
                if existing.exists() and f"kilde: {json.dumps(res.best.url, ensure_ascii=False)}" in existing.read_text(encoding="utf-8", errors="replace"):
                    break  # same job from an earlier run: overwrite it
                n += 1
                name = f"{base} ({n}).md"
            used.add(name.lower())
        (out / name).write_text(to_markdown(res), encoding="utf-8")
        return name

    def process(inp: JobInput) -> Result:
        res = fetch_job(inp)
        if client and res.best and res.best.text:
            apply_check(res, ai_check(client, res.best, body_markdown(res.best)))
        return res

    count = 0
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futs = {pool.submit(process, i): i for i in todo if i.kandidater}
        for fut in as_completed(futs):
            count += 1
            inp = futs[fut]
            try:
                res = fut.result()
            except Exception as ex:
                res = Result(inp, forsoeg=[{"url": inp.alle_links[0], "status": "fejl", "note": str(ex)[:200]}])
            results.append(res)
            tag = f"[{count}/{len(futs)}]"
            if res.best and res.best.text:
                name = save(res)
                label = {"ok": "OK  ", "ufuldstaendig": "HALV", "fejl": "FEJL"}[res.best.status]
                ai = f" | AI: {res.tjek['resultat']}" if res.tjek else ""
                if res.tjek and res.tjek.get("resultat") != "komplet":
                    ai += f" – {res.tjek.get('note')}"
                print(f"{tag} {label} {name}  ({len(res.best.text)} tegn{', ' + res.best.note if res.best.note else ''}){ai}")
            else:
                print(f"{tag} FEJL {inp.alle_links[0]}  ({'; '.join(f.get('note') or '' for f in res.forsoeg)})")

    for b in _all_browsers:
        try:
            b.close()
        except Exception:
            pass

    bad = [r for r in results if not r.komplet]
    report = out / "_ikke-hentet.md"
    if bad or failed_inputs:
        lines = ["# Job der ikke blev hentet komplet", ""]
        for r in sorted(bad, key=lambda r: r.inp.nr):
            notes = [f["note"] for f in r.forsoeg if f.get("note") and not (r.best and r.best.status == "ok")]
            if r.tjek and r.tjek.get("resultat") not in ("komplet", "fejl"):
                notes.append(f"AI-tjek ({r.tjek['resultat']}): {r.tjek.get('note')}")
                notes += [f"mangler: {x}" for x in r.tjek.get("mangler") or []]
            why = " / ".join(notes) or "Ukendt"
            title = r.best.meta.get("titel") if r.best else r.inp.alle_links[0]
            lines.append(f"- {title}: {why}\n  {' '.join(r.inp.alle_links)}")
        for i in failed_inputs:
            lines.append(f"- {i.alle_links[0]}: Ingen brugbare links: {', '.join(w for _, w in i.sprunget_over)}\n  {' '.join(i.alle_links)}")
        report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif report.exists():
        report.unlink()

    ok = sum(1 for r in results if r.komplet)
    print(f"\nFærdig: {ok} komplette, {len(bad)} ufuldstændige/fejl, {len(failed_inputs)} uden brugbart link. Mappe: {out}")
    if client:
        cost = _usage["in"] / 1e6 * PRICE_IN + _usage["out"] / 1e6 * PRICE_OUT
        checked = sum(1 for r in results if r.tjek)
        print(f"AI-tjek: {checked} job tjekket med {CHECK_MODEL}, {_usage['in']:,} + {_usage['out']:,} tokens, ca. {cost:.2f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
