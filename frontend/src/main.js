import { renderLoginView } from "./views/LoginView.js";
import { renderDashboard } from "./views/Dashboard.js";

const app = document.getElementById("app");

function router() {
  const hash = window.location.hash;
  if (!localStorage.getItem("token") || hash === "#login") {
    renderLoginView(app);
  } else {
    renderDashboard(app);
  }
}

window.addEventListener("hashchange", router);
router();
