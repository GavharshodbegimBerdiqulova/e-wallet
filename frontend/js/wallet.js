const TYPES = { topup: "To'ldirish", transfer_in: "Kirim", transfer_out: "Chiqim" };

// "1500,50" -> 150050 tiyin. Noto'g'ri yozilgan bo'lsa null
function toTiyin(text) {
  const match = text.replace(/\s/g, "").match(/^(\d{1,10})([.,](\d{1,2}))?$/);
  if (!match) return null;
  const tiyin = Number(match[1]) * 100 + Number((match[3] || "").padEnd(2, "0"));
  return tiyin > 0 ? tiyin : null;
}

async function loadDashboard() {
  const response = await api("/wallets/my");
  if (response.status === 404) {
    // hamyon event orqali ochiladi, bir-ikki soniya kechikishi mumkin
    showMessage("Hamyon ochilmoqda...", false);
    setTimeout(loadDashboard, 2000);
    return;
  }
  if (!response.ok) return showMessage(await errorText(response), true);

  const wallet = await response.json();
  showMessage("", false);
  document.getElementById("email").textContent = wallet.email;
  document.getElementById("number").textContent = formatNumber(wallet.number);
  document.getElementById("balance").textContent = formatMoney(wallet.balance);

  const history = await api("/wallets/my/transactions"); // birinchi sahifa: oxirgi 10 ta
  if (!history.ok) return showMessage(await errorText(history), true);

  const table = document.getElementById("transactions");
  table.textContent = "";
  for (const item of (await history.json()).results) {
    const row = document.createElement("tr");
    addCell(row, new Date(item.created_at).toLocaleString("ru-RU"));
    addCell(row, TYPES[item.type]);
    addCell(row, (item.type === "transfer_out" ? "-" : "+") + formatMoney(item.amount));
    addCell(row, formatMoney(item.balance_after));
    table.appendChild(row);
  }
}

// kiritilgan matn hamyon raqamimi yoki emailmi
function recipientData(text) {
  const digits = text.replace(/\s/g, "");
  return /^\d{16}$/.test(digits) ? { number: digits } : { email: text.trim() };
}

// top-up va transfer formasi
function setupMoneyForm(form) {
  const button = form.querySelector("button");
  // Kalit so'rov natijasi noma'lum bo'lsa (tarmoq uzildi, 502) saqlanib qoladi:
  // qayta bosilganda pul ikki marta yechilmaydi
  let key = null;
  form.addEventListener("input", () => (key = null));

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const amount = toTiyin(form.amount.value);
    if (amount === null) return showMessage("Summani to'g'ri kiriting, masalan 1500 yoki 1500,50.", true);

    const data = { amount };
    if (form.recipient) Object.assign(data, recipientData(form.recipient.value));
    key = key || crypto.randomUUID();
    button.disabled = true;

    try {
      const response = await api(form.dataset.path, {
        method: "POST",
        headers: { "Idempotency-Key": key },
        body: JSON.stringify(data),
      });
      if (response.status < 500) key = null;
      if (response.ok) {
        form.reset();
        showMessage("Bajarildi: " + formatMoney(amount), false);
      } else {
        showMessage(await errorText(response), true);
      }
    } catch {
      showMessage("Serverga ulanib bo'lmadi. Qayta urinib ko'ring.", true);
    }
    button.disabled = false;
    form.dispatchEvent(new Event("done"));
  });
}

const moneyForm = document.getElementById("money-form");
if (moneyForm) setupMoneyForm(moneyForm);
else loadDashboard();
