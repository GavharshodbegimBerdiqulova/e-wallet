const list = document.getElementById("list");
const filter = document.getElementById("filter");
const more = document.getElementById("more");
let page = 1;

async function load() {
  const query = "?page=" + page + (filter.value ? "&is_read=" + filter.value : "");
  const response = await api("/notifications/my" + query);
  if (!response.ok) return showMessage(await errorText(response), true);

  const data = await response.json();
  showMessage(data.count ? "" : "Bildirishnoma yo'q.", false);
  data.results.forEach(addItem);
  more.hidden = !data.next;
}

function addItem(item) {
  const li = document.createElement("li");
  const text = document.createElement("span");
  text.textContent = item.title + ": " + item.message;
  li.appendChild(text);

  if (!item.is_read) {
    li.className = "unread";
    const button = document.createElement("button");
    button.textContent = "O'qildi";
    button.addEventListener("click", async () => {
      const response = await api("/notifications/" + item.id + "/read", { method: "POST" });
      if (response.ok) reload();
    });
    li.appendChild(button);
  }
  list.appendChild(li);
}

function reload() {
  page = 1;
  list.textContent = "";
  load();
}

filter.addEventListener("change", reload);
more.addEventListener("click", () => {
  page += 1;
  load();
});
load();
