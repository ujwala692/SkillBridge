"use strict";
const $ = (id) => document.getElementById(id);
const LEVELS = ["", "Beginner", "Intermediate", "Advanced"];
const STORE = "sb:profile";

function loadProfile() {
  try { return JSON.parse(sessionStorage.getItem(STORE)); } catch { return null; }
}

function saveProfile(data) {
  sessionStorage.setItem(STORE, JSON.stringify(data));
}

async function api(path, body) {
  const response = await fetch(path, body && { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed. Try again.");
  return data;
}

function el(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

