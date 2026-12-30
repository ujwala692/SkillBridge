"use strict";
let careers = {}, skills = {};

function renderChips() {
  const all = [...new Set(Object.values(careers).flat().map((s) => s.name))];
  $("chips").replaceChildren(...all.map((name) => {
    const chip = el("button", "");
    chip.type = "button";
    const paint = () => {
      chip.textContent = skills[name] ? `${name}: ${skills[name]}` : name;
      chip.setAttribute("aria-pressed", Boolean(skills[name]));
    };
    chip.onclick = () => {
      const next = (LEVELS.indexOf(skills[name] || "") + 1) % LEVELS.length;
      if (next) skills[name] = LEVELS[next]; else delete skills[name];
      paint();
    };
    paint();
    return chip;
  }));
}

$("analyze").onclick = async () => {
  $("analyze").disabled = true;
  try {
    const data = { name: $("name").value, career: $("career").value, hours: Number($("hours").value), skills };
    saveProfile(await api("/api/profile", data));
    location.assign("/dashboard");
  } catch (error) {
    $("status").textContent = error.message;
    $("analyze").disabled = false;
  }
};

api("/api/careers").then((data) => {
  careers = data;
  $("career").replaceChildren(...Object.keys(data).map((c) => el("option", c)));
  const saved = loadProfile();
  if (saved) {
    $("name").value = saved.name;
    $("career").value = saved.career;
    $("hours").value = saved.hours;
    skills = saved.skills;
  }
  renderChips();
}).catch(() => { $("status").textContent = "Could not load careers. Refresh the page."; });
