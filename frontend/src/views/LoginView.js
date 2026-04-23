export function renderLoginView(container) {
  container.innerHTML = "";
  const wrapper = document.createElement("div");
  wrapper.style.cssText = "display: flex; align-items: center; justify-content: center; min-height: 100vh;";

  const card = document.createElement("div");
  card.className = "card";
  card.style.cssText = "width: 360px; padding: 40px; text-align: center;";

  card.innerHTML = `
    <h1 style="font-size: 28px; font-weight: 600; margin-bottom: 8px;">Pro Stock Advisor</h1>
    <p style="color: var(--text-secondary); margin-bottom: 32px; font-size: 14px;">台股智能分析終端</p>
    <input id="username" placeholder="Username" style="display: block; width: 100%; padding: 12px; border: 1px solid var(--border); border-radius: 8px; margin-bottom: 12px; font-size: 14px; outline: none;" />
    <input id="password" type="password" placeholder="Password" style="display: block; width: 100%; padding: 12px; border: 1px solid var(--border); border-radius: 8px; margin-bottom: 20px; font-size: 14px; outline: none;" />
    <button id="loginBtn" style="width: 100%; padding: 12px; background: var(--accent); color: white; border: none; border-radius: 8px; font-size: 16px; font-weight: 500; cursor: pointer;">登入</button>
    <p id="error" style="color: var(--negative); margin-top: 12px; font-size: 13px; display: none;"></p>
    <p style="color: var(--text-secondary); margin-top: 20px; font-size: 12px;">Demo: admin / pro2026</p>
  `;

  wrapper.appendChild(card);
  container.appendChild(wrapper);

  const btn = card.querySelector("#loginBtn");
  const errorEl = card.querySelector("#error");

  btn.addEventListener("click", async () => {
    const u = card.querySelector("#username").value;
    const p = card.querySelector("#password").value;
    errorEl.style.display = "none";

    try {
      const resp = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: u, password: p }),
      });
      if (!resp.ok) { errorEl.textContent = "登入失敗"; errorEl.style.display = "block"; return; }
      const data = await resp.json();
      localStorage.setItem("token", data.token);
      localStorage.setItem("username", data.name);
      window.location.hash = "#dashboard";
    } catch (e) {
      errorEl.textContent = "網路錯誤";
      errorEl.style.display = "block";
    }
  });

  return card;
}
