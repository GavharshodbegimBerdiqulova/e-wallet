const form = document.getElementById("auth-form");

function post(path, data) {
  return api(path, { method: "POST", body: JSON.stringify(data) });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form)); // formadagi hamma maydon

  try {
    if (form.dataset.mode === "register") {
      const registered = await post("/auth/register", data);
      if (!registered.ok) return showMessage(await errorText(registered), true);
    }

    const response = await post("/auth/login", data);
    if (response.status === 401) return showMessage("Email yoki parol noto'g'ri.", true);
    if (!response.ok) return showMessage(await errorText(response), true);

    saveTokens(await response.json());
    location.href = "dashboard.html";
  } catch {
    showMessage("Serverga ulanib bo'lmadi.", true);
  }
});
