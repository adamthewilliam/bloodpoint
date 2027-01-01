"use strict";
// Shows frames that Bloodpoint has drawn. Every decision about what is where was made before:
// this only picks the frame, scales it to the window, and handles keys and touches.
const deck = JSON.parse(document.getElementById("deck").textContent);
const stage = document.getElementById("stage");
const reader = document.getElementById("reader");
let place = { slide: 0, step: 0 };
let typed = "";

const steps = slide => deck.shapes[0].slides[slide].length;

// How wide a character of the font is, compared to its size.
const ratio = (() => {
  const context = document.createElement("canvas").getContext("2d");
  context.font = `100px ${getComputedStyle(stage).fontFamily}`;
  return context.measureText("0").width / 100 || 0.6;
})();

// The width of a cell for a shape in this window, in CSS pixels.
const cell = shape => Math.max(Math.min(innerWidth / shape.columns, innerHeight / shape.rows / 2), 1);

// Edges are on whole dots of the screen, so that there is never a gap between two boxes.
const snap = size => Math.round(size * (window.devicePixelRatio || 1)) / (window.devicePixelRatio || 1);

// The shape with the largest text, but one that leaves much of the window empty has to be a lot larger.
function best() {
  const score = shape => (cell(shape) ** 3 * shape.columns * shape.rows * 2) / (innerWidth * innerHeight);
  return deck.shapes.reduce((a, b) => (score(b) > score(a) ? b : a));
}

function put(element, x, y, columns, rows, w) {
  const s = element.style;
  s.left = `${snap(x * w)}px`;
  s.top = `${snap(y * w * 2)}px`;
  s.width = `${snap((x + columns) * w) - snap(x * w)}px`;
  s.height = `${snap((y + rows) * w * 2) - snap(y * w * 2)}px`;
  return element;
}

function build(frame, shape, w) {
  const out = [];
  const back = [];
  frame.r.forEach((id, y) => {
    for (const [x, columns, text, style] of deck.rows[id]) {
      const [color, background, flags, size] = deck.styles[style];
      const span = put(document.createElement("span"), x, y, columns, size, w);
      span.textContent = text;
      const s = span.style;
      s.color = color;
      s.fontSize = `${(w * size) / ratio}px`;
      s.lineHeight = `${w * 2 * size}px`;
      if (background) s.background = background;
      if (flags & 1) s.fontWeight = "bold";
      if (flags & 2) s.fontStyle = "italic";
      const lines = [flags & 4 && "underline", flags & 8 && "line-through"].filter(Boolean);
      if (lines.length) s.textDecorationLine = lines.join(" ");
      if (flags & 16) s.transform = "translateY(-15%) scale(.8)";
      out.push(span);
    }
  });
  for (const [image, x, y, columns, rows, cover, opacity] of frame.i || []) {
    const img = put(document.createElement("img"), x, y, columns, rows, w);
    img.src = deck.images[image];
    img.alt = "";
    img.style.objectFit = cover ? "cover" : "fill";
    img.style.opacity = opacity / 100;
    back.push(img);
  }
  for (const [x, y, columns, url] of frame.l || []) {
    const a = put(document.createElement("a"), x, y, columns, 1, w);
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.tabIndex = -1;
    out.push(a);
  }
  return [...back, ...out];
}

let moving = null;

// Ends a transition that is still going, so that only the slide itself is left.
function settle() {
  if (!moving) return;
  cancelAnimationFrame(moving.frame);
  moving.parts.forEach(part => part.remove());
  stage.style.visibility = "";
  moving = null;
}

// The same numbers as the terminal's curtain, but with smooth edges.
function drips(columns) {
  const out = [];
  while (out.length < columns) {
    const wide = 3 + Math.floor(Math.random() * 6);
    const long = Math.random();
    for (let x = 0; x < wide; x++) out.push(long * (0.45 + 0.55 * Math.sqrt(1 - ((x * 2 + 1) / wide - 1) ** 2)));
  }
  return out.slice(0, columns);
}

const falls = t => {
  const p = Math.min(Math.max(t, 0), 1);
  return p * (0.35 + 0.65 * p);
};

const styles = {
  // `old` lies on top of the new slide, and `canvas` on top of both.
  blood_curtain(old, canvas, back) {
    const [width, height] = [innerWidth, innerHeight];
    const columns = Math.ceil(width / Math.max(width / 110, 6));
    const drip = height * 0.45;
    const [ahead, behind] = [drips(columns + 1), drips(columns + 1)];
    const c = canvas.getContext("2d");
    const dots = window.devicePixelRatio || 1;
    canvas.width = width * dots;
    canvas.height = height * dots;
    c.scale(dots, dots);
    const edge = (ys, reverse) => {
      const points = ys.map((y, i) => [(i * width) / columns, y]);
      if (reverse) points.reverse();
      points.forEach(([x, y], i) => {
        if (i === 0) return c.lineTo(x, y);
        const [px, py] = points[i - 1];
        c.quadraticCurveTo(px, py, (px + x) / 2, (py + y) / 2);
      });
      c.lineTo(...points.at(-1));
    };
    return now => {
      // Going back pulls the blood up again: the same, played backwards.
      const time = back ? 1 - now : now;
      const front = falls(time / 0.62) * (height + drip) - drip;
      const tail = falls((time - 0.34) / 0.66) * (height + drip);
      const bottoms = ahead.map(a => front + a * drip);
      const tops = behind.map((b, i) => Math.min(tail - b * drip, bottoms[i]));
      // The old slide is still there below the blood, or above it when going back.
      const points = (back ? tops : bottoms).map((y, i) => `${(i * width) / columns}px ${y}px`).join(",");
      const far = back ? -height : height * 2;
      old.style.clipPath = `polygon(${points}, ${width}px ${far}px, 0 ${far}px)`;
      c.clearRect(0, 0, width, height);
      const paint = c.createLinearGradient(0, front + drip - height * 0.6, 0, front + drip);
      paint.addColorStop(0, "#8a0612");
      paint.addColorStop(1, "#d61424");
      c.fillStyle = paint;
      c.beginPath();
      c.moveTo(0, tops[0]);
      edge(tops, false);
      edge(bottoms, true);
      c.closePath();
      c.fill();
    };
  },
  fade: old => time => (old.style.opacity = 1 - time),
  slide_horizontal: (old, _, back) => time => {
    old.style.transform = `translateX(${(back ? 100 : -100) * time}%)`;
    stage.style.transform = time < 1 ? `translateX(${(back ? -100 : 100) * (1 - time)}vw)` : "";
  },
  collapse_horizontal: old => time => (old.style.clipPath = `inset(0 ${time * 50}%)`),
};

// Shows a change of slides. Any key or tap ends it early.
function transition(old, back) {
  const { style, ms } = deck.transition;
  const canvas = document.createElement("canvas");
  canvas.className = "over";
  document.body.append(old, canvas);
  moving = { parts: [old, canvas], frame: 0 };
  const draw = styles[style](old, canvas, back);
  const start = performance.now();
  const next = now => {
    const time = Math.min((now - start) / ms, 1);
    if (time >= 1) return settle();
    draw(time);
    moving.frame = requestAnimationFrame(next);
  };
  draw(0);
  moving.frame = requestAnimationFrame(next);
}

function show() {
  settle();
  const shape = best();
  const w = cell(shape);
  const frame = shape.slides[place.slide][place.step];
  Object.assign(stage.style, {
    width: `${shape.columns * w}px`,
    height: `${shape.rows * w * 2}px`,
    left: `${snap((innerWidth - shape.columns * w) / 2)}px`,
    top: `${snap((innerHeight - shape.rows * w * 2) / 2)}px`,
    background: frame.b || deck.base,
  });
  document.documentElement.style.background = document.body.style.background = frame.b || deck.base;
  stage.replaceChildren(...build(frame, shape, w));
  read(frame);
  history.replaceState(null, "", `#${place.slide + 1}${place.step ? `.${place.step}` : ""}`);
}

// Screen readers get the text of the slide, and its links.
function read(frame) {
  if (reader.dataset.text === frame.t) return;
  reader.dataset.text = frame.t;
  reader.textContent = frame.t;
  for (const url of new Set((frame.l || []).map(l => l[3]))) {
    const a = document.createElement("a");
    a.href = a.textContent = url;
    reader.append("\n", a);
  }
}

function go(slide, step = 0, animate = false) {
  if (slide < 0 || slide >= deck.titles.length) return;
  const from = place.slide;
  // Whole window, with what is there now.
  let old = null;
  if (animate && deck.transition && slide !== from && stage.childElementCount && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    settle();
    old = document.createElement("div");
    old.className = "over";
    old.style.background = document.body.style.background;
    const copy = stage.cloneNode(true);
    copy.removeAttribute("id");
    copy.classList.add("stage");
    old.append(copy);
    old.setAttribute("aria-hidden", "true");
  }
  place = { slide, step: Math.min(Math.max(step, 0), steps(slide) - 1) };
  show();
  if (old) transition(old, slide < from);
}

function next() {
  if (place.step + 1 < steps(place.slide)) go(place.slide, place.step + 1);
  else if (place.slide + 1 < deck.titles.length) go(place.slide + 1, 0, true);
  else if (deck.cycle) go(0);
}

function previous() {
  if (place.step > 0) go(place.slide, place.step - 1);
  else if (place.slide > 0) go(place.slide - 1, Infinity, true);
}

function toggle(id) {
  const box = document.getElementById(id);
  if (box.open) return box.close();
  document.querySelectorAll("dialog[open]").forEach(d => d.close());
  if (id === "slides") {
    box.querySelector("ol").replaceChildren(
      ...deck.titles.map((title, i) => {
        const a = document.createElement("a");
        a.href = `#${i + 1}`;
        a.textContent = title;
        if (i === place.slide) a.setAttribute("aria-current", "true");
        a.onclick = () => box.close();
        const li = document.createElement("li");
        li.append(a);
        return li;
      }),
    );
  }
  box.showModal();
}

const named = {
  ArrowRight: next, ArrowDown: next, PageDown: next, " ": next, l: next, j: next,
  ArrowLeft: previous, ArrowUp: previous, PageUp: previous, h: previous, k: previous,
  n: () => go(place.slide + 1),
  p: () => go(place.slide - 1),
  s: () => go(place.slide, Infinity),
  Home: () => go(0),
  End: () => go(deck.titles.length - 1),
  "?": () => toggle("keys"),
  o: () => toggle("slides"),
  f: () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()),
};

addEventListener("keydown", event => {
  if (event.ctrlKey && event.key === "p") {
    event.preventDefault();
    return toggle("slides");
  }
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  const open = document.querySelector("dialog[open]");
  if (open) {
    if (event.key === "?" || event.key === "o") open.close();
    return;
  }
  // `gg` goes to the first slide, `G` to the last, and `5G` to the fifth.
  if (/^[0-9]$/.test(event.key)) return void (typed += event.key);
  const before = typed;
  typed = "";
  if (event.key === "G") return go(before ? Number(before) - 1 : deck.titles.length - 1);
  if (event.key === "g") return before === "g" ? go(0) : void (typed = "g");
  if (!named[event.key]) return;
  event.preventDefault();
  named[event.key]();
});

// A tap on the left third goes back, and on the rest goes on. A swipe does what it looks like.
let start = null;
addEventListener("pointerdown", event => (start = event.isPrimary ? { x: event.clientX, y: event.clientY } : null));
addEventListener("pointerup", event => {
  if (!start || event.target.closest("a, dialog") || document.querySelector("dialog[open]")) return;
  const [dx, dy] = [event.clientX - start.x, event.clientY - start.y];
  start = null;
  if (String(getSelection())) return;
  if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) return dx < 0 ? next() : previous();
  if (Math.abs(dx) > 10 || Math.abs(dy) > 10) return;
  if (event.clientX < innerWidth / 3) previous();
  else next();
});

function follow() {
  const [slide, step] = location.hash.slice(1).split(".").map(Number);
  go(Math.min(Math.max((slide || 1) - 1, 0), deck.titles.length - 1), step || 0);
}

addEventListener("resize", show);
addEventListener("hashchange", follow);
follow();
