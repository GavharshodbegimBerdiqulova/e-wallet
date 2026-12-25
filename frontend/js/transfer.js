const form = document.getElementById("money-form");
const hint = document.getElementById("hint");
const profile = document.getElementById("profile");
const amountBlock = document.getElementById("amount-block");
const tip = document.getElementById("tip");
const sendButton = tip.querySelector("button");

// rasm yo'q bo'lsa ko'rsatiladigan kulrang doira
const NO_AVATAR = "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 2 2'><circle cx='1' cy='1' r='1' fill='%23cbd5e1'/></svg>";

let balance = 0;
let timer = null;
let searchId = 0; // eski qidiruv javobi yangisining ustiga yozilmasin

async function loadBalance() {
  const response = await api("/wallets/my");
  if (!response.ok) return showMessage(await errorText(response), true);
  balance = (await response.json()).balance;
  document.getElementById("my-balance").textContent = formatMoney(balance);
  checkAmount();
}

// summa noto'g'ri yoki balansdan katta bo'lsa tugma o'chiq, sababi tooltip'da
function checkAmount() {
  const amount = toTiyin(form.amount.value);
  let problem = "";
  if (amount === null) problem = "Summani kiriting, masalan 1500 yoki 1500,50";
  else if (amount > balance) problem = "Mablag' yetarli emas. Balans: " + formatMoney(balance);
  sendButton.disabled = problem !== "";
  tip.dataset.tip = problem;
}

function hideProfile() {
  searchId += 1;
  profile.hidden = true;
  amountBlock.hidden = true;
  hint.textContent = "";
}

async function search(query) {
  const id = ++searchId;
  hint.textContent = "Qidirilmoqda...";
  const response = await api("/wallets/lookup?" + new URLSearchParams(query));
  if (id !== searchId) return;
  if (!response.ok) {
    hint.textContent = await errorText(response);
    return;
  }

  const user = await response.json();
  hint.textContent = "";
  const name = (user.first_name + " " + user.last_name).trim();
  document.getElementById("name").textContent = name || "Ism kiritilmagan";
  document.getElementById("wallet-number").textContent = formatNumber(user.number);
  document.getElementById("avatar").src = user.avatar || NO_AVATAR;
  profile.hidden = false;
  amountBlock.hidden = false;
  checkAmount();
}

// email yoki raqam to'liq yozilganda qidiruv o'zi boshlanadi
form.recipient.addEventListener("input", () => {
  clearTimeout(timer);
  hideProfile();
  const query = recipientData(form.recipient.value);
  if (query.number) search(query);
  // email hali yozilayotgan bo'lishi mumkin (.co -> .com), shuning uchun biroz kutamiz
  else if (/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(query.email)) timer = setTimeout(() => search(query), 600);
});

form.amount.addEventListener("input", checkAmount);
form.addEventListener("reset", hideProfile);
form.addEventListener("done", loadBalance);
loadBalance();
