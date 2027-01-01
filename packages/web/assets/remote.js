"use strict";
const $ = id => document.getElementById(id);
let state = null;
let busy = false;
let ended = false;

async function ask(path, body) {
  const response = await fetch(path, {
    method: "POST",
    body,
    headers: { "X-Bloodpoint": sessionStorage.getItem("key") || "" },
    signal: AbortSignal.timeout(2500),
  });
  if (response.status === 403) {
    ended = true;
    sessionStorage.removeItem("key");
    throw new Error("This code was already used. Press R in the talk for a new one.");
  }
  if (!response.ok) throw new Error("Something went wrong.");
  return response;
}

const two = n => String(n).padStart(2, "0");

function show(next) {
  state = next;
  $("where").textContent = `${state.slide + 1} / ${state.slides}` + (state.steps > 1 ? ` · step ${state.step + 1} of ${state.steps}` : "");
  $("title").textContent = state.title;
  $("notes").textContent = state.notes.join("\n\n") || "No notes for this slide.";
  $("following").textContent = state.next ? `Next: ${state.next}` : "This is the last slide.";
  const { seconds: s } = state;
  $("timer").textContent = `${s >= 3600 ? Math.floor(s / 3600) + ":" : ""}${two(Math.floor(s / 60) % 60)}:${two(s % 60)}${state.running ? "" : " ⏸"}`;
  $("message").textContent = "";
}

// A tap says which slide it was for. So sending it again when no answer came can't skip a slide.
async function tap(what) {
  if (!state || busy || ended) return;
  busy = true;
  const body = JSON.stringify({ what, slide: state.slide, step: state.step, running: state.running });
  for (let tries = 0; tries < 4; tries++) {
    try {
      show(await (await ask("/tap", body)).json());
      break;
    } catch (e) {
      $("message").textContent = ended ? e.message : "Trying again…";
      if (ended) break;
    }
  }
  busy = false;
  refresh();
}

async function refresh() {
  if (busy || ended) return;
  try {
    const next = await (await ask("/state", "")).json();
    if (!busy) show(next);
  } catch (e) {
    $("message").textContent = ended ? e.message : "The talk can't be reached. Trying again…";
  }
}

async function start() {
  const secret = location.hash.slice(1);
  history.replaceState(null, "", "/");
  try {
    if (secret) sessionStorage.setItem("key", await (await ask("/pair", secret)).text());
    await refresh();
  } catch (e) {
    $("message").textContent = e.message;
  }
  setInterval(refresh, 500);
}

$("next").onclick = () => tap("next");
$("back").onclick = () => tap("back");
$("timer").onclick = () => tap("timer");
$("reset").onclick = () => tap("reset");
start();
