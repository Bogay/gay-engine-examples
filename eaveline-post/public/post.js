// The button that copies the town. Without this script the text can still be chosen by hand.
const button = document.getElementById("copy");
const town = document.getElementById("town");
if (button && town) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(town.value);
    } catch {
      town.select();
      if (!document.execCommand("copy")) return;
    }
    const words = button.textContent;
    button.textContent = button.dataset.done;
    setTimeout(() => (button.textContent = words), 2000);
  });
}
