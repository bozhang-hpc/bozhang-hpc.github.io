#!/usr/bin/env python3
"""Get the numbers for the globe on the home page ("Visitors") from GoatCounter.

.github/workflows/deploy.yml runs this every night and whenever the site is published; README.md
explains the setup.

    scripts/visitors.py <output.json>

The file is only written when there is something to show, and without it the home page has no globe.
If GoatCounter doesn't answer, the file gets the numbers that are online, so that the globe stays.
"""
import datetime
import json
import os
import pathlib
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request

# Settings (a value set from outside wins, for trying things out)
SHOW_FROM = int(os.environ.get("SHOW_FROM", 10))  # the globe appears at this many page visits
ONLINE = os.environ.get("VISITORS_ONLINE", "https://www.bozhang-hpc.com/visitors.json")
GOATCOUNTER = os.environ.get("GOATCOUNTER_URL", "https://{code}.goatcounter.com")
WAIT = float(os.environ.get("RETRY_SECONDS", 15))

# Where to put the dots, and the names that differ from GoatCounter's
PLACES = json.loads(pathlib.Path(__file__).with_name("visitors-places.json").read_text("utf-8"))


def get(address, token=None):
    """Read JSON from an address, trying three times if the connection fails."""
    headers = {"Accept": "application/json", "User-Agent": "visitor-globe"}
    final = [400, 401, 403, 404]  # trying again wouldn't help
    if token:
        headers["Authorization"] = f"Bearer {token}"
        # GoatCounter wrongly answers "not found" when a key is used for the first time, or for the
        # first time in 24 hours; the next request works (github.com/arp242/goatcounter/issues/948)
        final.remove(404)
    for attempt in (1, 2, 3):
        try:
            request = urllib.request.Request(address, headers=headers)
            with urllib.request.urlopen(request, timeout=30) as answer:
                return json.load(answer)
        except urllib.error.HTTPError as error:
            if error.code in final or attempt == 3:
                raise
        except (OSError, ValueError):
            if attempt == 3:
                raise
        time.sleep(WAIT)


def online():
    """The numbers that the website shows now, or None."""
    try:
        return get(ONLINE)
    except (OSError, ValueError):
        return None


def plain(name):
    """A region's name without accents and words like "Oblast", which not every source uses."""
    name = unicodedata.normalize("NFKD", name.lower().replace("st.", "saint"))
    words = re.findall(r"[a-z]+", re.sub(r"['’\u0300-\u036f]", "", name))
    extra = "autonomous region republic oblast krai okrug of the city hui uygur uyghur zhuang zhuangzu zizhiqu"
    return " ".join(word for word in words if word not in extra.split()) or name


def read_goatcounter(code, token):
    """The numbers since the first visit, in the form that the home page uses."""
    api = GOATCOUNTER.format(code=code) + "/api/v0/stats"
    since = "start=2026-01-01T00:00:00Z"  # earlier than the first visit; the default is one week

    def rows(page):
        found = []
        while True:
            time.sleep(0.3)  # at most four requests per second are allowed
            answer = get(f"{api}/{page}?{since}&limit=100&offset={len(found)}", token)
            found += answer.get("stats") or []
            if not answer.get("more") or not answer.get("stats"):
                return found

    total = get(f"{api}/total?{since}", token)
    days = sorted(day["day"][:10] for day in total.get("stats") or [] if day.get("daily"))
    countries, places = [], []
    for row in rows("locations"):
        country, count = row.get("id"), row["count"]
        if not country:  # an address without a known place
            continue
        name = PLACES["names"].get(country, row["name"])
        countries.append([name, count])
        # A dot per region where GoatCounter knows it; what is left goes to the middle of the country
        if country in PLACES["regions"]:
            known = {plain(key): (f"{key}, {name}", *at) for key, at in PLACES["regions"][country].items()}
            dots = {}
            for region in rows(f"locations/{country}"):
                if at := known.get(plain(region["name"])):
                    dots[at] = dots.get(at, 0) + region["count"]
            places += [[*at, visits] for at, visits in dots.items()]
            count -= sum(dots.values())
        if count > 0 and country in PLACES["countries"]:
            places.append([name, *PLACES["countries"][country], count])
    return {
        "since": days[0] if days else None,
        "updated": datetime.date.today().isoformat(),
        "visits": total["total"],
        "countries": countries,
        "places": sorted(places, key=lambda place: (-place[3], place[0])),
    }


def main(output):
    code = os.environ.get("GOATCOUNTER_CODE", "").strip()
    code = re.sub(r"^https?://|\.goatcounter\.com.*$", "", code)  # accept the full address too
    token = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
    if not code and not token:
        print("Visits aren't counted yet, so there is no globe (see README.md).")
        return
    now, problem = online(), None
    try:
        if not code or not token:
            problem = "Add both secrets, GOATCOUNTER_CODE and GOATCOUNTER_TOKEN (see README.md)."
        elif not re.fullmatch(r"[A-Za-z0-9-]+", code):
            problem = "GOATCOUNTER_CODE should be the name in front of .goatcounter.com (see README.md)."
        else:
            new = read_goatcounter(code, token)
    except urllib.error.HTTPError as error:
        if error.code in (401, 403):
            problem = "GoatCounter refused the API key. Create a new one that may read statistics, and update the GOATCOUNTER_TOKEN secret (see README.md)."
        elif error.code == 400:
            problem = "GoatCounter has no site with this code. Check the GOATCOUNTER_CODE secret (see README.md)."
        else:
            problem = "unreachable"
    except (OSError, ValueError, KeyError, TypeError):
        problem = "unreachable"

    if problem:
        new = now
        if problem == "unreachable":
            print("::warning::GoatCounter gave no usable answer, so the globe keeps the numbers that are online.")
        else:
            print(f"::error::{problem}")
    elif new["visits"] < SHOW_FROM or not new["countries"]:
        print(f"{new['visits']} page visits so far. The globe appears at {SHOW_FROM}, with at least one known country.")
        new = None
    elif now and all(new[key] == now.get(key) for key in new if key != "updated"):
        print("No new visits since the last update.")
        new = now
    else:
        print(f"{new['visits']} page visits from {len(new['countries'])} countries and regions.")
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
                file.write("changed=true\n")
    if new:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(new, ensure_ascii=False), encoding="utf-8")
    if problem and problem != "unreachable":
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: scripts/visitors.py <output.json>")
    main(pathlib.Path(sys.argv[1]))
