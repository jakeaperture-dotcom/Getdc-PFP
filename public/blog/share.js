const copy = document.querySelector("[data-copy]");
const link = document.querySelector('link[rel="canonical"]').href;
const feedback = document.querySelector(".share-status");
copy.hidden = false;
copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(link);
    feedback.textContent = "Link copied";
  } catch {
    feedback.textContent = "Copy this link manually";
    const input = document.createElement("input");
    input.readOnly = true;
    input.value = link;
    input.setAttribute("aria-label", "Article link");
    feedback.append(input);
    input.select();
  }
});
