const filters = document.querySelector(".filters");
const buttons = filters.querySelectorAll("button");
const cards = document.querySelectorAll("[data-topic]");

function selectTopic() {
  const topic = new URLSearchParams(location.search).get("topic");
  const selected = [...buttons].find(button => button.textContent === topic) || buttons[0];
  for (const button of buttons) {
    button.setAttribute("aria-pressed", String(button === selected));
  }
  for (const card of cards) {
    card.hidden = selected !== buttons[0] && card.dataset.topic !== selected.textContent;
  }
}

for (const button of buttons) {
  button.addEventListener("click", () => {
    const url = new URL(location.href);
    if (button === buttons[0]) url.searchParams.delete("topic");
    else url.searchParams.set("topic", button.textContent);
    history.replaceState(null, "", url);
    selectTopic();
  });
}
selectTopic();
filters.hidden = false;
