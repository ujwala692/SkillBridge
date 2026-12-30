"use strict";
$("demo").onclick = () => {
  saveProfile({
    name: "Asha (demo)", career: "Full Stack Developer", hours: 10,
    skills: { HTML: "Advanced", CSS: "Intermediate", JavaScript: "Intermediate", Python: "Beginner" },
  });
  location.assign("/dashboard");
};
