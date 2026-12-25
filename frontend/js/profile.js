const form = document.getElementById("profile-form");
const image = document.getElementById("avatar");
let avatar = null; // yangi rasm tanlangandagina yuboriladi

function show(user) {
  form.first_name.value = user.first_name;
  form.last_name.value = user.last_name;
  if (user.avatar) {
    image.src = user.avatar;
    image.hidden = false;
  }
}

// katta rasmni 200x200 qilib kichraytiradi (o'rtasidan kvadrat kesib)
async function resize(file) {
  const bitmap = await createImageBitmap(file);
  const side = Math.min(bitmap.width, bitmap.height);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 200;
  canvas
    .getContext("2d")
    .drawImage(bitmap, (bitmap.width - side) / 2, (bitmap.height - side) / 2, side, side, 0, 0, 200, 200);
  return canvas.toDataURL("image/jpeg", 0.8);
}

form.photo.addEventListener("change", async () => {
  const file = form.photo.files[0];
  if (!file) return;
  try {
    avatar = await resize(file);
    image.src = avatar;
    image.hidden = false;
  } catch {
    avatar = null;
    showMessage("Bu faylni rasm sifatida ochib bo'lmadi.", true);
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = { first_name: form.first_name.value, last_name: form.last_name.value };
  if (avatar) data.avatar = avatar;

  const response = await api("/users/me", { method: "PATCH", body: JSON.stringify(data) });
  if (!response.ok) return showMessage(await errorText(response), true);
  show(await response.json());
  showMessage("Saqlandi.", false);
});

api("/users/me").then(async (response) => {
  if (!response.ok) return showMessage(await errorText(response), true);
  show(await response.json());
});
