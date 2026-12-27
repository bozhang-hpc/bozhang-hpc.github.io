// Conferences page: the days left until each open paper deadline. They are worked out in the browser,
// because the page isn't built again every day. A deadline ends at midnight "anywhere on Earth", which
// is 12:00 UTC on the next day.
const DAY = 24 * 60 * 60 * 1000;

for (const label of document.querySelectorAll("[data-deadline]")) {
  const left = Date.parse(label.dataset.deadline) + 1.5 * DAY - Date.now();
  const days = Math.floor(left / DAY);
  if (left <= 0) {
    label.textContent = "Closed";
    label.closest("tr").classList.remove("conf-open");
  } else {
    label.textContent = days === 0 ? "Last day" : days === 1 ? "1 day left" : `${days} days left`;
  }
  label.hidden = false;
}
