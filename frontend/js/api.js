// Frontend faqat gateway bilan gaplashadi
const API_URL = "http://localhost:8000/api/v1";

function saveTokens(data) {
  localStorage.setItem("access", data.access);
  if (data.refresh) localStorage.setItem("refresh", data.refresh);
}

function logout() {
  localStorage.clear();
  location.href = "index.html";
}

function send(path, options) {
  const headers = { "Content-Type": "application/json", ...options.headers };
  const access = localStorage.getItem("access");
  if (access) headers["Authorization"] = "Bearer " + access;
  return fetch(API_URL + path, { ...options, headers });
}

// access token tugagan bo'lsa (401), refresh token bilan yangisini olib, so'rovni qaytaradi
async function api(path, options = {}) {
  let response = await send(path, options);
  if (response.status !== 401 || path.startsWith("/auth/")) return response;

  const refresh = await fetch(API_URL + "/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: localStorage.getItem("refresh") }),
  });
  if (!refresh.ok) {
    logout();
    return response;
  }
  saveTokens(await refresh.json());
  return send(path, options);
}

// DRF xatosini bitta matnga aylantiradi
async function errorText(response) {
  try {
    const data = await response.json();
    return data.detail || Object.values(data).flat().join(" ");
  } catch {
    return "Xatolik yuz berdi (" + response.status + ").";
  }
}

// tiyin -> "50 000,00 so'm" (float ishlatilmaydi)
function formatMoney(tiyin) {
  const som = String(Math.trunc(tiyin / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  const rest = String(tiyin % 100).padStart(2, "0");
  return som + "," + rest + " so'm";
}

// 1234567812345678 -> "1234 5678 1234 5678"
function formatNumber(number) {
  return number.replace(/(\d{4})(?=\d)/g, "$1 ");
}

function showMessage(text, isError) {
  const element = document.getElementById("message");
  element.textContent = text;
  element.className = isError ? "error" : "success";
}

function addCell(row, text) {
  const cell = document.createElement("td");
  cell.textContent = text; // textContent: serverdan kelgan matn HTML sifatida bajarilmaydi
  row.appendChild(cell);
}

const logoutButton = document.getElementById("logout");
if (logoutButton) logoutButton.addEventListener("click", logout);

// login va register'dan boshqa sahifalar token talab qiladi
if (!document.body.classList.contains("public") && !localStorage.getItem("access")) {
  location.href = "index.html";
}
