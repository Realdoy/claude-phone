// The sample call: lights up each line as it is spoken.
const card = document.getElementById("call"), audio = document.getElementById("audio"), play = document.getElementById("play");
const lines = [...card.querySelectorAll("li")], clock = document.getElementById("clock"), label = play.querySelector("span");
const show = () => {
  const t = audio.currentTime, now = lines.findLastIndex(l => t >= +l.dataset.at);
  clock.textContent = "0:" + String(Math.floor(t)).padStart(2, "0");
  lines.forEach((l, i) => { l.classList.toggle("now", i === now); l.classList.toggle("past", i < now); });
};
const end = () => { audio.pause(); audio.currentTime = 0; card.classList.remove("on"); label.textContent = play.dataset.play; clock.textContent = "0:00"; };
play.onclick = () => {
  if (card.classList.contains("on")) return end();
  card.classList.add("on"); label.textContent = play.dataset.stop; show();
  audio.play().catch(end);
};
audio.ontimeupdate = () => card.classList.contains("on") && show();
audio.onended = end;

for (const b of document.querySelectorAll(".copy")) b.onclick = async () => {
  const was = b.textContent, code = b.parentElement.querySelector("code");
  try { await navigator.clipboard.writeText(code.textContent); b.textContent = b.dataset.done; setTimeout(() => (b.textContent = was), 1800); }
  catch { getSelection().selectAllChildren(code); }
};
