// Draws the Conferences page's tables from list.json, which the workflow "Update conferences" keeps up to
// date. Only this page loads these files, and Hugo copies them without reading them, so a mistake in them
// can't affect the rest of the website. An entry with a mistake is left out, and the others are shown.

const DAY = 24 * 60 * 60 * 1000;
const SHORT = { month: "short", day: "numeric" };
const CCF = { A: "#ef4444", B: "#ea580c", C: "#2563eb" }; // the badge colors of the Publications page

// Deadlines are "anywhere on Earth", where a day ends at 12:00 UTC on the next one
const today = new Date(Date.now() - DAY / 2).toISOString().slice(0, 10);

/** An element. What is in it is shown as text and never read as HTML. */
function make(tag, className, ...content) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.append(...content);
  return element;
}

/** A date such as "2027-01-18" as "Jan 18, 2027", or in another style. Anything else is an error. */
function show(date, style = { ...SHORT, year: "numeric" }) {
  if (!/^\d{4}-\d\d-\d\d$/.test(date)) throw new TypeError(`not a date: ${date}`);
  return new Intl.DateTimeFormat("en-US", { ...style, timeZone: "UTC" }).format(new Date(date));
}

/** What stands under "Paper deadline". `next` is the round that is still open. */
function deadline(rounds, next, over) {
  if (!next) {
    const last = rounds.at(-1);
    return [make("span", "conf-closed", last ? show(last.paper) : over ? "–" : "To be announced")];
  }
  const days = Math.floor((Date.parse(next.paper) + 1.5 * DAY - Date.now()) / DAY);
  const left = days < 1 ? "Last day" : days === 1 ? "1 day left" : `${days} days left`;
  const cell = [make("b", "", show(next.paper)), " ", make("span", "conf-left", left)];
  if (next.was) cell.push(make("small", "", `Extended from ${show(next.was, SHORT)}`));
  // After an extension, it isn't certain that an abstract deadline in the past is still the right one
  const closed = next.abstract < today;
  if (next.abstract && !(closed && next.was)) {
    cell.push(make("small", "", `Abstract: ${show(next.abstract, SHORT)}${closed ? " (closed)" : ""}`));
  }
  return cell;
}

/** An entry of the list as a table row, with what it takes to sort it. A mistake in it is an error. */
function read({ name, full, ccf, year, url, start, end, place, rounds }) {
  if (![name, place].every((text) => typeof text === "string" && text.trim())) throw new TypeError("no name or place");
  if (!Number.isInteger(year) || !start.startsWith(`${year}-`)) throw new TypeError(`not the year: ${year}`);
  if (!/^https?:\/\//.test(url)) throw new TypeError(`not an address: ${url}`);

  const link = make("a", "pub-venue", name);
  Object.assign(link, { href: url, title: full ?? name, target: "_blank", rel: "noopener" });
  const label = make("span", "conf-name", link);
  if (Object.hasOwn(CCF, ccf)) {
    const badge = make("span", "pub-badge", `CCF-${ccf}`);
    badge.style.backgroundColor = CCF[ccf];
    label.append(" ", badge);
  }

  const sameMonth = start.slice(0, 7) === end.slice(0, 7);
  const dates = show(start, SHORT) + (start === end ? "" : `–${show(end, sameMonth ? { day: "numeric" } : SHORT)}`);
  const over = end < today;
  const next = over ? undefined : rounds.find((round) => round.paper >= today);
  const cells = [[label], deadline(rounds, next, over), [dates], [place]];
  return {
    name,
    year,
    start,
    over,
    // The open deadlines come first, then what is still to be announced, what is closed and what is over
    order: next ? `0 ${next.paper}` : `${over ? 3 : rounds.length ? 2 : 1} ${start}`,
    row: make("tr", next ? "conf-open" : "", ...cells.map((cell) => make("td", "", ...cell))),
  };
}

const by = (field) => (a, b) => (a[field] > b[field]) - (a[field] < b[field]);

function table(entries) {
  const titles = ["Conference", "Paper deadline", "Dates", "Location"].map((title) => make("th", "", title));
  const rows = entries.map((entry) => entry.row);
  return make("table", "conf", make("thead", "", make("tr", "", ...titles)), make("tbody", "", ...rows));
}

/** A table per year. Past years are folded. */
function draw(list) {
  const entries = [];
  let broken = 0;
  for (const entry of list.conferences) {
    try {
      entries.push(read(entry));
    } catch (error) {
      console.warn("Left out of the list:", entry, error);
      broken += 1;
    }
  }
  if (!entries.length) throw new Error("There is nothing to show");

  const content = [];
  const names = [...new Set(entries.map((entry) => entry.name))].sort();
  for (const year of new Set(entries.map((entry) => entry.year).sort((a, b) => b - a))) {
    const these = entries.filter((entry) => entry.year === year);
    if (these.every((entry) => entry.over)) {
      content.push(make("details", "conf-past", make("summary", "", year), table(these.sort(by("start")))));
      continue;
    }
    content.push(make("h3", "conf-year", year), table(these.sort(by("order"))));
    // Who is missing, once most are there. An entry that was left out may well be announced
    const missing = names.filter((name) => !these.some((entry) => entry.name === name));
    if (!broken && missing.length && missing.length < these.length) {
      content.push(make("p", "conf-missing", `Not announced yet: ${missing.join(", ")}`));
    }
  }
  if (broken) {
    const some = broken === 1 ? "One conference" : `${broken} conferences`;
    content.push(make("p", "conf-missing", `${some} can’t be shown right now.`));
  }
  return content;
}

async function start() {
  const box = document.getElementById("conference-list");
  try {
    const answer = await fetch(new URL("list.json", import.meta.url));
    if (!answer.ok) throw new Error(`list.json: HTTP ${answer.status}`);
    const list = await answer.json();
    box.replaceChildren(...draw(list));
    const changed = show(list.updated, { month: "long", day: "numeric", year: "numeric" });
    document.getElementById("conference-list-date").textContent = `Last change: ${changed}.`;
  } catch (error) {
    console.error(error);
    if (box.querySelector("table")) return; // only the date is missing
    box.replaceChildren(make("p", "conf-note", "The list can’t be shown right now. Please try again later."));
  }
}
start();
