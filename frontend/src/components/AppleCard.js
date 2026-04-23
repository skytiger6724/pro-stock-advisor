export function AppleCard({ children, className = "", onClick }) {
  const el = document.createElement("div");
  el.className = `card ${className}`;
  el.style.cssText = "padding: 16px; transition: transform 0.2s ease; cursor: pointer;";
  el.addEventListener("mouseenter", () => el.style.transform = "scale(1.02)");
  el.addEventListener("mouseleave", () => el.style.transform = "scale(1)");
  if (onClick) el.addEventListener("click", onClick);
  if (typeof children === "function") children(el);
  else el.append(children);
  return el;
}
