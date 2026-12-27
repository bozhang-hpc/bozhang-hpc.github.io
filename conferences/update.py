#!/usr/bin/env python3
"""Update the list that the website's Conferences page shows.

.github/workflows/conferences.yml runs this every night, apart from the website's own publishing.
README.md explains how to add or drop a conference.

    conferences/update.py <list.json>

Most dates come from the open data set ccf-deadlines. Conferences that it lacks are read from their
own websites, and what neither has is in by-hand.yaml. Around a deadline, the conference's website is
also checked for an extension, because those can take months to reach the data set.

What can't be read or makes no sense stays as it was in the last list, which is on the branch
conferences-list. So after a problem a date may be old or missing, but it is never a guess. The list
to start from, and the one that the local preview shows, is static/conferences/list.json.
"""
import collections
import concurrent.futures
import datetime
import html
import http.client
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# --- Settings -------------------------------------------------------------------------------------

# Conferences in ccf-deadlines: the name on the page, and the file under conference/ in the data set.
# When a conference moves to another address, the data set has the new one.
DATA_SET = {
    "SC": "DS/sc",
    "HPDC": "DS/hpdc",
    "ICS": "DS/ics",
    "IPDPS": "DS/ipdps",
    "PPoPP": "DS/ppopp",
    "ICPP": "DS/icpp",
    "Cluster": "DS/cluster",
    "Euro-Par": "DS/europar",
    "CCGrid": "DS/ccgrid",
    "HPCA": "DS/hpca",
    "ASPLOS": "DS/asplos",
    "EuroSys": "DS/eurosys",
    "PACT": "DS/pact",
}

# Conferences that it lacks. These keep their address, so the dates can be read there:
# - pages: where to look; {year} stands for 2027 and {yy} for 27
# - paper, abstract: the text with the deadline, as a pattern (see `lines` for how a page is read)
# - link: what the list links to, if it isn't the first page
WEBSITES = {
    "ISC": {
        "full": "ISC High Performance",
        "pages": ["https://isc-hpc.com/", "https://isc-hpc.com/submissions/research-paper/"],
        "paper": r"^(.+)\nFull Submission Deadline",
        "abstract": r"^(.+)\nAbstract Deadline",
    },
    "HiPC": {
        "full": "IEEE International Conference on High Performance Computing, Data, and Analytics",
        "ccf": "C",
        "pages": ["https://hipc.org/", "https://hipc.org/papers/"],
        "paper": r"^(?:Abstract and )?Paper Submission[^:\n]*:\s*(.+)",
        "abstract": r"^Abstract Submission[^:\n]*:\s*(.+)",
    },
    "eScience": {
        "full": "IEEE International Conference on eScience",
        "pages": ["https://www.escience-conference.org/{year}/", "https://www.escience-conference.org/{year}/call-for-papers"],
        "paper": r"^(.+)\nPaper Submissions(?! Due)|^Paper Submissions Due:(.+)",
    },
    "PASC": {
        "full": "Platform for Advanced Scientific Computing Conference",
        "pages": ["https://pasc-conference.org/", "https://pasc-conference.org/pasc{yy}/submission/"],
        "paper": r"^(.+)\s+Deadline for full paper submissions",
        "link": "https://pasc-conference.org/pasc{yy}/",
    },
}

STATES = (  # a place that ends in one of these is in the USA
    "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois "
    "Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri "
    "Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington "
    "Wisconsin Wyoming"
).split()

PAST_YEARS = 3  # how many years the list goes back
CHECK_FROM, CHECK_UNTIL = 30, 14  # look for an extension from 30 days before a deadline to 14 after
LONGEST_EXTENSION = 35  # days; a date after that is something else

# (A value set from outside wins, for trying things out)
FILES = os.environ.get("CCF_DEADLINES", "https://raw.githubusercontent.com/ccfddl/ccf-deadlines/main/conference")
BRANCH = "https://raw.githubusercontent.com/bozhang-hpc/bozhang-hpc.github.io/conferences-list"
LAST = os.environ.get("LAST_LIST", f"{BRANCH}/list.json")
PAUSE = float(os.environ.get("PAUSE_SECONDS", 10))  # between two pages of a website; some ask for this

HERE = pathlib.Path(__file__).resolve().parent
BY_HAND = HERE / "by-hand.yaml"
START = HERE.parent / "static" / "conferences" / "list.json"

# --- Reading web pages ----------------------------------------------------------------------------

FAILED = (OSError, ValueError, http.client.HTTPException)  # what `get` can raise


def get(address, attempts=3):
    """Read an address: where it leads to, and the text there."""
    request = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0 (compatible; conference-dates)"})
    limit = 60 if attempts > 1 else 30  # seconds
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=limit) as answer:
                until, page = time.monotonic() + limit, bytearray()
                while part := answer.read1(100_000):
                    page += part
                    if time.monotonic() > until or len(page) > 5_000_000:
                        raise TimeoutError("the answer takes too long or is too long")
                if answer.length:  # the connection ended before the page did
                    raise http.client.IncompleteRead(page, answer.length)
                return answer.geturl(), page.decode("utf-8", "replace")
        except FAILED as error:
            if attempt == attempts or getattr(error, "code", 500) < 500:  # trying again wouldn't help
                raise
        time.sleep(PAUSE)


def lines(page):
    """The text of a web page, line by line. A table row is one line, and struck-out text is in ⟦⟧."""
    page = re.sub(r"(?s)<!--.*?-->", " ", page)
    page = re.sub(r"(?is)<(script|style|noscript|svg|head)\b.*?</\1>", " ", page)
    page = re.sub(r"\s+", " ", page)
    page = re.sub(r"(?i)<(\w+)\b[^>]*line-through[^>]*>(.*?)</\1>", r"⟦\2⟧", page)
    page = re.sub(r"(?i)<(?:del|s|strike)\b[^>]*>", "⟦", page)
    page = re.sub(r"(?i)</(?:del|s|strike)>", "⟧", page)
    page = re.sub(r"(?i)</t[dh]>\s*<t[dh]", " | <td", page)
    blocks = "br|p|div|li|[uo]l|tr|table|h[1-6]|d[dtl]|section|article|header|footer|main|nav"
    page = re.sub(rf"(?i)</?(?:{blocks})\b[^>]*>", "\n", page)
    page = re.sub(r"(?i)</?(?:su[bp]|wbr)\b[^>]*>", "", page)
    found, struck = [], False
    for line in html.unescape(re.sub(r"<[^>]+>", " ", page)).split("\n"):
        line = ("⟦" if struck else "") + re.sub(r"\s+", " ", line).strip(" |")
        struck = line.rfind("⟦") > line.rfind("⟧")
        line = re.sub(r"⟦\s*⟧", "", line + ("⟧" if struck else "")).strip()
        if line:
            found.append(line)
    return found


MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
MONTH = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?"
    r"|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?"
)
DATE = re.compile(
    rf"\b(?P<month>{MONTH})\s*(?P<day>\d\d?)(?:st|nd|rd|th)?\b(?!:\d)(?:,?\s*(?P<year>20\d\d)\b)?"
    rf"|\b(?P<day2>\d\d?)(?:st|nd|rd|th)?\s*(?:of\s+)?(?P<month2>{MONTH})(?:,?\s*(?P<year2>20\d\d)\b)?"
    r"|\b(?P<year3>20\d\d)-(?P<month3>\d\d)-(?P<day3>\d\d)\b",
    re.I,
)
SPAN = re.compile(
    rf"(?P<m1>{MONTH})\s*(?P<d1>\d\d?)(?:\s*(?:-|to)\s*(?P<m2>{MONTH})?\s*(?P<d2>\d\d?))?,?\s*(?P<y>20\d\d)?"
    rf"|(?P<e1>\d\d?)\s*(?P<n1>{MONTH})?\s*(?:-|to)\s*(?P<e2>\d\d?)\s*(?P<n2>{MONTH}),?\s*(?P<z>20\d\d)?",
    re.I,
)


def month(name):
    return MONTHS.index(name[:3].lower()) + 1


def dates(text, near=None):
    """The dates in a text, in its order. Without a year, it is the one closest to `near`, if given."""
    for match in DATE.finditer(text):
        g = match.groupdict()
        number = int(g["month3"]) if g["month3"] else month(g["month"] or g["month2"])
        day, year = int(g["day"] or g["day2"] or g["day3"]), g["year"] or g["year2"] or g["year3"]
        options = []
        for y in [int(year)] if year else [near.year + n for n in (-1, 0, 1)] if near else []:
            try:
                options.append(datetime.date(y, number, day))
            except ValueError:  # such as February 30
                pass
        if options:
            yield min(options, key=lambda option: abs((option - near).days)) if near else options[0]


def valid(text):
    """The text without what is struck out."""
    return re.sub(r"\s*⟦[^⟧]*⟧", "", text)


def span(text, year):
    """The first and last day in a text such as "June 30 - July 3, 2027", or None."""
    match = SPAN.fullmatch(re.sub(r"\s*[‐-―~]\s*", "-", str(text)).strip())
    if not match:
        return None
    g = match.groupdict()
    if g["m1"]:
        first, last = (month(g["m1"]), int(g["d1"])), (month(g["m2"] or g["m1"]), int(g["d2"] or g["d1"]))
    else:
        first, last = (month(g["n1"] or g["n2"]), int(g["e1"])), (month(g["n2"]), int(g["e2"]))
    try:
        return [datetime.date(int(g["y"] or g["z"] or year), *day) for day in (first, last)]
    except ValueError:
        return None


# --- The sources ----------------------------------------------------------------------------------


def place(text):
    """The city and the country: "St. louis, Missouri, U.S.A." becomes "St. Louis, USA"."""
    text = re.sub(r"\s+", " ", str(text)).replace("U.S.A.", "USA").strip(" .")
    text = re.sub(r"(?<![,\s]) USA$", ", USA", text)
    parts = [part.strip() for part in text.split(",") if part.strip()]
    if len(parts) > 2 and re.search(r"(?i)universit|politecnico|place|hotel|cent(er|re)\b", parts[0]):
        del parts[0]  # the venue
    short = {"United Kingdom": "UK", "United States": "USA", "The Netherlands": "Netherlands"}
    tidy = []
    for part in dict.fromkeys(parts[:1] + parts[-1:]):
        part = part.title() if part.isupper() and len(part) > 3 else part[:1].upper() + part[1:]
        tidy.append(short.get(part, re.sub(r"(?<=St\. )[a-z]", lambda letter: letter[0].upper(), part)))
    if len(tidy) > 1 and tidy[-1] in STATES:
        tidy[-1] = "USA"
    return ", ".join(tidy)[:60]


def fits(deadline, first):
    """Whether a deadline can belong to a conference. The one of the year before is further away."""
    return 14 <= (first - deadline).days <= 420


def edition(name, full, ccf, year, link, days, where, rounds):
    """One conference in one year. Refuses what can't be right."""
    if not days or days[0].year != year or not 0 <= (days[1] - days[0]).days < 12:
        raise ValueError("its dates are unclear")
    if abs(year - datetime.date.today().year) > 5:
        raise ValueError("its year is unclear")
    if not re.fullmatch(r"https?://[\w.~/?=&%#+-]+", link):
        raise ValueError("its address is unclear")
    kept = []
    for abstract, paper in rounds:
        if paper and fits(paper, days[0]):
            kept.append({"paper": paper.isoformat()})
            if abstract and 0 <= (paper - abstract).days <= 45:
                kept[-1]["abstract"] = abstract.isoformat()
    return {
        "name": name,
        "full": full,
        "ccf": ccf,
        "year": year,
        "url": link,
        "start": days[0].isoformat(),
        "end": days[1].isoformat(),
        "place": place(where),
        "rounds": kept,
    }


def checked(entry):
    """An entry of a list or of by-hand.yaml in its proper form. Refuses one with a mistake."""
    if missing := [key for key in ("name", "full", "year", "url", "start", "end", "place") if not entry.get(key)]:
        raise ValueError(f"it has no `{'`, `'.join(missing)}`")
    if entry.get("ccf") not in ("A", "B", "C", None):
        raise ValueError("`ccf` can only be A, B or C")
    day = lambda value: datetime.date.fromisoformat(str(value)) if value else None
    rounds = [{key: str(value) for key, value in r.items() if value} for r in entry.get("rounds") or []]
    if not all("paper" in r for r in rounds):
        raise ValueError("one of its `rounds` has no `paper`")
    c = edition(
        str(entry["name"]), str(entry["full"]), entry.get("ccf"), int(entry["year"]), str(entry["url"]),
        [day(entry["start"]), day(entry["end"])], entry["place"],
        [(day(r.get("abstract")), day(r["paper"])) for r in rounds],
    )  # fmt: skip
    for kept, r in zip(c["rounds"], rounds):
        if "was" in r and day(r["was"]) < day(r["paper"]):
            kept["was"] = r["was"]
    if c["rounds"] != rounds:
        raise ValueError("its deadlines don't fit together or to its dates")
    if entry.get("by_hand"):
        c["by_hand"] = True
    return c


def parse_yaml(text):
    """Python can't read YAML by itself. Ruby can, and both macOS and GitHub's machines have it."""
    program = """
        require "yaml"; require "json"; require "date"
        print JSON.generate(YAML.safe_load(STDIN.read, permitted_classes: [Date, Time]))
    """
    command = ["ruby", "-E", "UTF-8", "-e", program]
    ruby = subprocess.run(command, input=text, capture_output=True, encoding="utf-8")
    if ruby.returncode:
        reason = re.search(r"\(<unknown>\): (.+?) \(Psych", ruby.stderr)
        raise ValueError(reason[1] if reason else ruby.stderr.strip()[:300])
    return json.loads(ruby.stdout)


def day_on_earth(moment, zone):
    """The date "anywhere on Earth" (UTC-12) of a deadline in the data set. None if it is still "TBD"."""
    try:
        moment = datetime.datetime.fromisoformat(f"{str(moment)[:10]} {str(moment)[11:19] or '23:59:59'}")
    except ValueError:
        return None
    offset = re.fullmatch(r"UTC([+-]\d+)?", str(zone))  # the other value is "AoE"
    return (moment - datetime.timedelta(hours=12 + int(offset[1] or 0) if offset else 0)).date()


def read_data_set(name, log):
    """The editions of a conference in ccf-deadlines, by year. One that can't be right is None."""
    conference = parse_yaml(get(f"{FILES}/{DATA_SET[name]}.yml")[1])[0]
    ccf = (conference.get("rank") or {}).get("ccf")
    found = {}
    for one in conference["confs"]:
        year = int(one["year"])
        if year < datetime.date.today().year - PAST_YEARS:
            continue
        try:
            day = lambda moment: day_on_earth(moment, one.get("timezone"))
            rounds = [(day(r.get("abstract_deadline")), day(r["deadline"])) for r in one["timeline"]]
            found[year] = edition(
                name, conference["description"], ccf if ccf in ("A", "B", "C") else None, year,
                str(one["link"]), span(one["date"], year), one["place"], rounds,
            )  # fmt: skip
        except (ValueError, KeyError, TypeError) as error:
            log(f"{name} {year} in the data set is skipped: {error}")
            found[year] = None
    return found


def read_website(name, log):
    """The editions of this year and next year, as far as the conference's website has them."""
    site = WEBSITES[name]
    this_year, seen, found = datetime.date.today().year, {}, {}
    for year in (this_year, this_year + 1):
        fill = lambda address: address.format(year=year, yy=year % 100)
        for address in map(fill, site["pages"]):
            if address in seen:
                continue
            time.sleep(PAUSE if seen else 0)
            try:
                seen[address] = "\n".join(lines(get(address)[1]))
            except urllib.error.HTTPError as error:
                if error.code != 404:
                    raise
                seen[address] = ""  # not there yet
        text = "\n".join(seen[fill(address)] for address in site["pages"])

        # "June 7-11, 2027" and "Hamburg, Germany", behind a separator or on the next line
        when = rf"(?im)^({MONTH} \d[^\n|·]{{0,24}}?\b{year})\s*[\n|·]\s*([^\n|·\d]+, [^\n|·\d]+)$"
        match = next((m for m in re.finditer(when, text) if span(m[1], year)), None)
        if not match:
            continue
        days = span(match[1], year)

        def deadline(pattern):
            """The latest date that fits, because the one before an extension may be there too."""
            fitting = []
            for m in re.finditer(pattern, text, re.I | re.M) if pattern else []:
                said = " ".join(group for group in m.groups() if group)
                options = list(dates(valid(said))) or list(dates(said))  # PASC strikes out what has passed
                fitting += [option for option in options if fits(option, days[0])]
            return max(fitting, default=None)

        try:
            found[year] = edition(
                name, site["full"], site.get("ccf"), year, fill(site.get("link", site["pages"][0])),
                days, match[2], [(deadline(site.get("abstract")), deadline(site["paper"]))],
            )  # fmt: skip
        except ValueError as error:
            log(f"{name} {year} on its website is skipped: {error}")
    if not found:
        log(f"{name}: its website has no dates for {this_year} or {this_year + 1} that this script understands")
    return found


def read_by_hand(known, log):
    """The entries in by-hand.yaml, by name and year. If it can't be read, the ones it had before."""
    if not BY_HAND.exists():
        return {}
    try:
        entries = parse_yaml(BY_HAND.read_text("utf-8")) or []
        for entry in entries:
            if not isinstance(entry, dict) or not {"name", "year"} <= entry.keys():
                raise ValueError(f"an entry has no `name` or no `year`: {entry}")
        return {(str(entry["name"]), int(entry["year"])): entry for entry in entries}
    except Exception as error:
        log(f"conferences/by-hand.yaml can't be read, so its entries stay as they were: {error}", serious=True)
        return {key: c for key, c in known.items() if c.get("by_hand")}


# --- Extensions -----------------------------------------------------------------------------------

# Words in a line, or in a link, that is not about the regular papers' deadline
OTHER_TRACK = (
    r"artifact|poster|workshop|tutorial|panel|demo|doctoral|ph\.?d|student|award|proposal|industr|short|birds|\bbof"
    r"|visa|hotel|travel|grant|sponsor|exhibit|journal|special|competition|challenge|hackathon|progress|nominat|talk"
)
OTHER_STEP = r"notif|accept|camera|final (version|paper|manuscript)|author|rebuttal|respon|review|early|revis|breaking"
OTHER_PAGE = r"accept|camera|program|schedule|committee|past|previous|regist|venue|\b(pdf|png|jpe?g|zip|ics|docx?)$"


def later(known, pages, abstract=False, not_these=()):
    """A later date that a website gives for a deadline, or None.

    Only clear cases count: the old date is struck out or directly followed by the new one, or the
    line says that the deadline was extended.
    """
    has = lambda words, text: re.search(words, text, re.I)
    found = []
    for line in (line for page in pages for line in page if len(line) <= 400):
        if abstract:
            about = has(r"\babstracts?\b", line) and not has(r"\b(papers?|manuscripts?)\b", line)
        else:
            about = has(r"\b(papers?|manuscripts?|submissions?|submit|submitted)\b", line)
            about = about and not has(r"abstract|regist", line)
        if not about or has(f"{OTHER_TRACK}|{OTHER_STEP}", line):
            continue
        text = valid(line)
        new = [d for d in dates(text, known) if 0 < (d - known).days <= LONGEST_EXTENSION and d not in not_these]
        if not new:
            continue
        struck = known in dates(re.sub("[⟦⟧]", " ", line), known) and known not in dates(text, known)
        called = has(r"\bexten(d|ded|sion)\b(?! (abstract|version|papers))|\bnew deadline\b", line)
        called = called and not has(r"\b(no|not|without|any)\b.{0,20}\bexten", line)
        each = list(DATE.finditer(text))
        follows = any(
            known in dates(a[0], known) and max(new) in dates(b[0], known)
            and re.fullmatch(r"[\s,;:()/→>]*(aoe)?[\s,;:()/→>]*", text[a.end() : b.start()], re.I)
            for a, b in zip(each, each[1:])
        )  # fmt: skip
        if struck or called or follows:
            found.append(max(new))
    # The date that most lines give, or the earlier one if in doubt
    return min(collections.Counter(found).items(), key=lambda item: (-item[1], item[0]))[0] if found else None


def related(address, page, year):
    """The other pages of a website that may give the deadlines, the most promising ones first."""
    host = lambda url: re.sub(r"^www\.", "", urllib.parse.urlsplit(url).netloc.lower())
    found = {}
    for target, text in re.findall(r"(?is)<a\b[^>]*?href\s*=\s*[\"']?([^\"'\s>#]+)[^>]*>(.*?)</a>", page):
        target = urllib.parse.urljoin(address, html.unescape(target))
        about = html.unescape(re.sub(r"<[^>]+>|\s+", " ", text))
        about += " " + re.sub(r"[-_/.]", " ", urllib.parse.urlsplit(target).path)
        if not target.startswith("http") or host(target) != host(address) or target == address:
            continue
        if re.search(f"{OTHER_TRACK}|{OTHER_PAGE}", about, re.I) or set(re.findall(r"20\d\d", about)) - {str(year)}:
            continue
        promising = (3, r"\bdates?\b|deadline"), (2, r"\bcfp\b|call for .*papers?"), (1, r"\bcalls?\b|submi|author|papers?\b")
        for points, words in promising:
            if re.search(words, about, re.I):
                found[target] = max(points, found.get(target, 0))
    return sorted(found, key=lambda target: -found[target])[:8]


def check_extensions(conference, today, log):
    """Around its deadlines, see on the conference's website whether they were extended."""
    day, title = datetime.date.fromisoformat, f"{conference['name']} {conference['year']}"
    soon = [r for r in conference["rounds"] if -CHECK_UNTIL <= (day(r["paper"]) - today).days <= CHECK_FROM]
    if not soon:
        return
    try:
        address, front = get(conference["url"])
    except FAILED as error:
        log(f"{title}: its website can't be read, so an extension would go unnoticed ({error})")
        return
    pages = [lines(front)]
    for target in related(address, front, conference["year"]):
        time.sleep(PAUSE)
        try:
            pages.append(lines(get(target, attempts=1)[1]))
        except FAILED:
            pass
    for r in soon:
        others = [day(value) for other in conference["rounds"] if other is not r for value in other.values()]
        if new := later(day(r["paper"]), pages, not_these=others):
            print(f"{title}: according to its website, the deadline was extended from {r['paper']} to {new}.")
            r["was"], r["paper"] = r["paper"], new.isoformat()
        if "abstract" in r and (new := later(day(r["abstract"]), pages, abstract=True, not_these=others)):
            r["abstract"] = min(new.isoformat(), r["paper"])


# --- Putting it together --------------------------------------------------------------------------


def carry_over(new, old):
    """Keep what the sources don't say any more or not yet, such as a deadline that was taken down."""
    if not new["rounds"]:
        new["rounds"] = old["rounds"]
    if len(new["rounds"]) != len(old["rounds"]):
        return
    day = datetime.date.fromisoformat
    for now, before in zip(new["rounds"], old["rounds"]):
        first = before.get("was", before["paper"])
        if first <= now["paper"] < before["paper"]:  # the data set doesn't have the extension yet
            now.update(before)
        elif 0 < (day(now["paper"]) - day(first)).days <= LONGEST_EXTENSION:
            now["was"] = first


def update(known, today, log):
    """Tonight's list, from the sources and from the editions known so far."""

    def read(name):
        # Without what was entered by hand, because that is added again below
        mine = {year: c for (other, year), c in known.items() if other == name and not c.get("by_hand")}
        try:
            if name in DATA_SET:  # what is over stays on the list, even if the data set drops it
                over = {year: c for year, c in mine.items() if c["end"] < today.isoformat()}
                found = {**over, **read_data_set(name, log)}
            else:
                found = {**mine, **read_website(name, log)}
            for year, c in found.items():
                if c and name in DATA_SET:
                    check_extensions(c, today, log)
                if c and year in mine:
                    carry_over(c, mine[year])
            return [c for c in (c or mine.get(year) for year, c in found.items()) if c]
        except Exception as error:  # whatever it is, the other conferences should not suffer from it
            # An outage passes by itself. A file that was moved or can't be understood is worth an email
            network = isinstance(error, (OSError, http.client.HTTPException)) and not isinstance(error, FileNotFoundError)
            serious = name in DATA_SET and not (network and getattr(error, "code", 500) >= 429)
            log(f"{name} can't be read, so its dates stay as they are ({error!r})", serious)
            return list(mine.values())

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        found = {(c["name"], c["year"]): c for part in pool.map(read, [*DATA_SET, *WEBSITES]) for c in part}

    for key, entry in read_by_hand(known, log).items():
        others = {}
        if entry.get("rounds"):  # a correction doesn't have to repeat what is right
            others = found.get(key) or known.get(key, {})
        elif key in found:
            continue  # it isn't needed any more
        try:
            found[key] = checked({**others, **entry, "by_hand": True})
        except Exception as error:
            log(f"{key[0]} {key[1]} in conferences/by-hand.yaml has a mistake: {error}", serious=True)
            if known.get(key, {}).get("by_hand"):
                found[key] = known[key]

    newest = min(max(year for _, year in found), today.year + 1)
    kept = [c for c in found.values() if c["year"] >= newest - PAST_YEARS]
    return sorted(kept, key=lambda c: (-c["year"], c["start"], c["name"]))


def last_list():
    """The list from the last update, or None if there is none yet."""
    try:
        return json.loads(get(LAST)[1])
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def describe(c):
    deadlines = ", ".join(r["paper"] for r in c["rounds"]) or "?"
    return f"{c['start']} to {c['end']}, {c['place']}, papers due {deadlines}, {c['url']}"


def main(output):
    errors = []

    def log(message, serious=False):
        print(f"::{'error' if serious else 'warning'}::{message}")
        if serious:
            errors.append(message)

    # Deadlines are "anywhere on Earth": a day is over when it is over at UTC-12
    today = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=12)).date()
    start = json.loads(START.read_text("utf-8"))
    try:
        last = last_list()
        entries = start["conferences"] + (last["conferences"] if last else [])
    except (*FAILED, KeyError, TypeError) as error:  # it may know what no source has any more
        sys.exit(f"::error::The last list can't be read, so there is no new one: {LAST} ({error!r})")
    known = {}
    for c in entries:
        try:
            c = checked(c)
            known[c["name"], c["year"]] = c
        except Exception as error:
            log(f"An entry of the last list is left out: {error}: {c}")
    new = {"updated": today.isoformat(), "conferences": update(known, today, log)}

    if last and last["conferences"] == new["conferences"]:
        print("Nothing has changed since the last update.")
        new = last
    else:
        for c in new["conferences"]:
            before = known.get((c["name"], c["year"]))
            if c != before:
                print(f"{c['name']} {c['year']}: {describe(before) if before else 'new'} => {describe(c)}")

    output.parent.mkdir(parents=True, exist_ok=True)
    rows = ",\n".join(json.dumps(c, ensure_ascii=False) for c in new["conferences"])  # one per line, to compare
    output.write_text(f'{{"updated": "{new["updated"]}", "conferences": [\n{rows}\n]}}\n', encoding="utf-8")
    print(f"{len(new['conferences'])} entries, last changed on {new['updated']}.")
    if new is not last and "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
            file.write("changed=true\n")
    if errors:
        sys.exit(1)  # so that GitHub sends an email


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: conferences/update.py <list.json>")
    main(pathlib.Path(sys.argv[1]))
