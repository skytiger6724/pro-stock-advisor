import { AppleCard } from "../components/AppleCard.js";
import { StockTag } from "../components/StockTag.js";

const MOCK_DATA = [
  { ticker: "2330", name: "台積電", price: 892, change: +2.34, tags: ["技術面偏多", "外資大買", "KD低檔黃金交叉"], signal: "bullish" },
  { ticker: "2317", name: "鴻海", price: 187, change: -1.23, tags: ["技術面偏空", "空頭排列"], signal: "bearish" },
  { ticker: "2454", name: "聯發科", price: 1245, change: +0.87, tags: ["法人偏多", "RSI超買"], signal: "bullish" },
  { ticker: "2881", name: "兆豐金", price: 34.2, change: +0.15, tags: ["多頭排列", "法人偏多"], signal: "bullish" },
];

async function loadDashboard(container) {
  const token = localStorage.getItem("token");
  if (!token) { window.location.hash = "#login"; return; }

  const header = container.querySelector("header");
  const grid = container.querySelector("#stock-grid");

  // Show loading
  grid.innerHTML = '<div style="text-align:center;padding:40px;"><div class="spinner" style="margin:0 auto;"></div><p style="margin-top:12px;color:var(--text-secondary);">載入中...</p></div>';

  try {
    // Fetch stock list
    const snapResp = await fetch("/api/market/snapshot", {
      headers: { "Authorization": `Bearer ${token}` }
    });
    if (!snapResp.ok) throw new Error("Snapshot fetch failed");
    const snapshot = await snapResp.json();

    // Fetch individual stock analyses in parallel (limit to 6)
    const stocks = snapshot.stocks?.slice(0, 6) || [];
    const end = new Date().toISOString().split("T")[0];
    const start = new Date(Date.now() - 180 * 86400000).toISOString().split("T")[0];

    const analyses = await Promise.allSettled(
      stocks.map(s => fetch(`/api/stock/${s.ticker}?start=${start}&end=${end}`, {
        headers: { "Authorization": `Bearer ${token}` }
      }).then(r => r.json()))
    );

    const validAnalyses = analyses
      .filter(a => a.status === "fulfilled" && !a.value.detail)
      .map(a => a.value);

    if (validAnalyses.length > 0) {
      renderStockCards(grid, validAnalyses.map(a => ({
        ticker: a.ticker,
        name: a.name,
        price: a.current_price,
        change: a.change_1d,
        tags: a.tags,
        signal: a.technical_signal.signal,
      })));
    } else {
      // Fallback to mock
      renderStockCards(grid, MOCK_DATA);
    }
  } catch (e) {
    console.warn("API unavailable, using mock data:", e.message);
    renderStockCards(grid, MOCK_DATA);
  }
}

export function renderDashboard(container) {
  container.innerHTML = "";

  const header = document.createElement("div");
  header.style.cssText = "padding: 20px; background: var(--surface); border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center;";
  header.innerHTML = `
    <div>
      <h1 style="font-size: 22px; font-weight: 600;">Pro Stock Advisor</h1>
      <p style="color: var(--text-secondary); font-size: 13px; margin-top: 2px;">台股智能分析</p>
    </div>
    <div style="display: flex; align-items: center; gap: 12px;">
      <input id="search" placeholder="搜尋股票..." style="padding: 8px 14px; border: 1px solid var(--border); border-radius: 8px; font-size: 14px; outline: none; width: 200px;" />
      <span id="user" style="color: var(--text-secondary); font-size: 14px;"></span>
      <button id="logoutBtn" style="padding: 6px 14px; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; font-size: 13px; cursor: pointer;">登出</button>
    </div>
  `;
  container.appendChild(header);

  const grid = document.createElement("div");
  grid.id = "stock-grid";
  grid.style.cssText = "display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; padding: 20px;";
  container.appendChild(grid);

  const username = localStorage.getItem("username") || "";
  header.querySelector("#user").textContent = `歡迎, ${username}`;

  loadDashboard(container);

  header.querySelector("#search").addEventListener("input", (e) => {
    const q = e.target.value.toLowerCase();
    const cards = grid.querySelectorAll(".stock-card");
    cards.forEach(card => {
      const text = card.textContent.toLowerCase();
      card.style.display = text.includes(q) ? "" : "none";
    });
  });

  header.querySelector("#logoutBtn").addEventListener("click", () => {
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    window.location.hash = "#login";
  });
}

function renderStockCards(container, stocks) {
  stocks.forEach(stock => {
    const card = new AppleCard();
    card.className = "stock-card";
    card.style.cssText = card.style.cssText + "padding: 20px;";

    const signalColor = stock.signal === "bullish" ? "var(--positive)" : stock.signal === "bearish" ? "var(--negative)" : "var(--text-secondary)";

    card.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
        <div>
          <span style="font-size: 20px; font-weight: 600;">${stock.name}</span>
          <span style="color: var(--text-secondary); font-size: 13px; margin-left: 8px;">${stock.ticker}</span>
        </div>
        <span style="font-size: 20px; font-weight: 600;">${stock.price}</span>
      </div>
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
        <span style="color: ${signalColor}; font-size: 14px; font-weight: 500;">${stock.signal === "bullish" ? "偏多" : stock.signal === "bearish" ? "偏空" : "中立"}</span>
        <span style="color: ${stock.change >= 0 ? "var(--positive)" : "var(--negative)"}; font-size: 14px; font-weight: 500;">
          ${stock.change >= 0 ? "+" : ""}${stock.change}%
        </span>
      </div>
      <div style="display: flex; flex-wrap: wrap; gap: 6px;">
        ${stock.tags.map(tag => `<span style="display: inline-block; padding: 3px 10px; background: var(--bg); border-radius: 6px; font-size: 12px; color: var(--text-secondary);">${tag}</span>`).join("")}
      </div>
    `;
    container.appendChild(card);
  });
}
