export function StockTag({ label, type = "neutral" }) {
  const el = document.createElement("span");
  el.className = `tag ${type}`;
  el.textContent = label;
  return el;
}
