// Pixel office: watch your CrewAI agents work.
// Each event from Python ({t, kind, agent, detail, ok, target}) moves the little characters.

const W = 320, H = 150, S = 3;            // art pixels, and screen pixels per art pixel
const MIN_GAP = 420;                       // ms between two shown events, so it stays readable
const BUBBLE_MS = 1800;

const SPRITE = [
  "..HHHHHH..",
  ".HHHHHHHH.",
  ".HSSSSSSH.",
  ".SSESSESS.",
  ".SSSSSSSS.",
  "..SSMMSS..",
  "...SSSS...",
  ".CCCCCCCC.",
  "CCCCCCCCCC",
  "CCCCCCCCCC",
];
const HAIR = ["#3B2A1A", "#14181F", "#8A4B22", "#C9A15B", "#5A3E2B"];
const SKIN = ["#F2C9A0", "#C68B59", "#E8B48A", "#8D5A3B", "#F5D3B5"];

function wrapWords(text, width, maxLines) {
  const lines = [""];
  for (const word of String(text).split(/\s+/)) {
    const cur = lines[lines.length - 1];
    if (!cur) lines[lines.length - 1] = word;
    else if ((cur + " " + word).length <= width) lines[lines.length - 1] = cur + " " + word;
    else lines.push(word);
  }
  const out = lines.slice(0, maxLines);
  if (lines.length > maxLines) out[maxLines - 1] = out[maxLines - 1].slice(0, width - 1) + "…";
  return out;
}

function el(tag, style, text) {
  const e = document.createElement(tag);
  if (style) e.style.cssText = style;
  if (text !== undefined) e.textContent = text;
  return e;
}

function render({ model, el: root }) {
  root.innerHTML = "";
  const wrap = el("div", "font-family:Inter,Helvetica,Arial,sans-serif;max-width:960px;border-radius:12px;overflow:hidden;border:1px solid #D8D1C3;background:#FBF9F4");
  const canvas = el("canvas", "width:100%;display:block;image-rendering:pixelated;background:#2B2D42");
  canvas.width = W * S; canvas.height = H * S;
  const status = el("div", "display:flex;gap:8px;padding:10px;flex-wrap:wrap;border-top:1px solid #D8D1C3");
  const log = el("div", "font-family:'JetBrains Mono',Menlo,Consolas,monospace;font-size:13px;line-height:1.5;padding:8px 12px;color:#4A5361;border-top:1px solid #D8D1C3;min-height:60px;max-height:140px;overflow-y:auto;background:#fff");
  wrap.append(canvas, status, log);
  root.append(wrap);
  const ctx = canvas.getContext("2d");

  let agents = [];            // {role, color, x, mode, bubble, bubbleUntil, shield, shieldUntil, jumpAt, card}
  let papers = [];            // {from, to, t0, dur, label}
  let confetti = [];
  let queue = [];             // pending events, sorted by t
  let nextShowAt = 0;
  const FR = model.get("lang") === "fr";
  const T = (en, fr) => (FR ? fr : en);
  let title = model.get("title") || T("Mission control", "Centre de contrôle");

  function setAgents(list) {
    agents = list.map((a, i) => {
      const n = list.length;
      const x = Math.round((W / (n + 1)) * (i + 1)) - 14;
      const card = el("div", `flex:1;min-width:150px;border-radius:8px;padding:6px 10px;background:#fff;border:2px solid ${a.color}`);
      const name = el("div", `font-weight:700;font-size:13px;color:#14181F`, a.role);
      const doing = el("div", "font-size:12px;color:#4A5361;min-height:16px", T("waiting…", "en attente…"));
      card.append(name, doing);
      return { role: a.role, color: a.color, x, mode: "idle", bubble: "", bubbleUntil: 0, shield: "", shieldUntil: 0,
               jumpAt: 0, hair: HAIR[i % HAIR.length], skin: SKIN[i % SKIN.length], card, doing };
    });
    status.innerHTML = "";
    agents.forEach(a => status.append(a.card));
  }

  function find(role) {
    if (!role) return null;
    const r = role.trim().toLowerCase();
    return agents.find(a => a.role.trim().toLowerCase() === r) ||
           agents.find(a => r.includes(a.role.trim().toLowerCase()) || a.role.trim().toLowerCase().includes(r)) || null;
  }

  function addLog(icon, text) {
    const line = el("div", "", `${icon} ${text}`);
    log.append(line);
    while (log.children.length > 60) log.removeChild(log.firstChild);
    log.scrollTop = log.scrollHeight;
  }

  function say(a, text, mode) {
    if (!a) return;
    a.bubble = text; a.bubbleUntil = performance.now() + BUBBLE_MS;
    if (mode) a.mode = mode;
    a.doing.textContent = text;
  }

  // ---- turning events into animation -------------------------------------------------
  let lastDone = null;
  function apply(e) {
    const a = find(e.agent);
    switch (e.kind) {
      case "crew_start":
        agents.forEach(x => { x.mode = "idle"; x.doing.textContent = T("waiting…", "en attente…"); x.shield = ""; });
        addLog("🚀", T("The crew starts working", "L'équipe se met au travail"));
        break;
      case "agent_start":
        if (lastDone && a && lastDone !== a) papers.push({ from: lastDone, to: a, t0: performance.now(), dur: 900, label: "" });
        say(a, T("starting: ", "commence : ") + (e.detail || T("a task", "une tâche")), "working");
        addLog("🧑‍💼", `${e.agent} ${T("starts", "commence")} : ${e.detail || T("a task", "une tâche")}`);
        break;
      case "thinking":
        if (a && a.mode !== "tool") { a.mode = "working"; a.doing.textContent = T("thinking…", "réfléchit…"); }
        break;
      case "tool_start":
        say(a, "🔧 " + e.detail, "tool");
        addLog("🔧", `${e.agent} ${T("uses the tool", "utilise l'outil")} “${e.detail}”`);
        break;
      case "tool_done":
        if (a) { a.mode = "working"; a.doing.textContent = T("read the tool's answer", "lit la réponse de l'outil"); }
        break;
      case "delegate": {
        const b = find(e.target);
        if (a && b && a !== b) {
          papers.push({ from: a, to: b, t0: performance.now(), dur: 1000, label: "?" });
          papers.push({ from: b, to: a, t0: performance.now() + 1400, dur: 1000, label: "!" });
        }
        say(a, T("asks ", "demande à ") + (e.target || T("a coworker", "un collègue")), "tool");
        addLog("🤝", T(`${e.agent} asks ${e.target || "a coworker"} for help`, `${e.agent} demande de l'aide à ${e.target || "un collègue"}`));
        break;
      }
      case "guard_start":
        if (a) { a.shield = "checking"; a.shieldUntil = performance.now() + 60000; a.doing.textContent = T("guardrail is checking the work…", "le garde-fou vérifie le travail…"); }
        addLog("🛡️", T(`Guardrail checks ${e.agent}'s work`, `Le garde-fou vérifie le travail de ${e.agent}`));
        break;
      case "guard_done":
        if (a) { a.shield = e.ok ? "pass" : "fail"; a.shieldUntil = performance.now() + 2600; }
        if (e.ok) { say(a, T("guardrail: ✓ accepted", "garde-fou : ✓ accepté")); addLog("✅", T(`Guardrail accepted ${e.agent}'s work`, `Le garde-fou accepte le travail de ${e.agent}`)); }
        else { say(a, T("guardrail: ✗ redo it!", "garde-fou : ✗ à refaire !")); addLog("❌", `${T("Guardrail rejected it", "Le garde-fou refuse")} : ${e.detail || T("try again", "réessaie")}`); }
        break;
      case "agent_done":
        if (a) { a.mode = "done"; a.jumpAt = performance.now(); a.doing.textContent = T("✓ done", "✓ terminé"); lastDone = a; }
        addLog("📄", `${e.agent} ${T("finished", "a terminé")}`);
        break;
      case "error":
        if (a) say(a, "⚠ " + (e.detail || T("error", "erreur")), "error");
        addLog("⚠️", `${e.agent || T("Crew", "Équipe")} : ${e.detail || T("something went wrong", "un problème est survenu")}`);
        break;
      case "crew_done":
        agents.forEach(x => { x.mode = "done"; x.jumpAt = performance.now() + Math.random() * 300; });
        for (let i = 0; i < 80; i++) confetti.push({ x: Math.random() * W, y: -Math.random() * 40, vy: 25 + Math.random() * 30,
          vx: (Math.random() - 0.5) * 20, c: ["#E9A23B", "#4FD1BE", "#F2EAD6", "#C2552E", "#7FB3D5"][i % 5], t0: performance.now() });
        addLog("🎉", T("Mission complete!", "Mission accomplie !"));
        break;
      case "note":
        addLog("💬", e.detail || "");
        break;
    }
  }

  function receive(e) {
    queue.push(e);
    queue.sort((p, q) => (p.t || 0) - (q.t || 0));
  }

  model.on("msg:custom", (msg) => {
    if (msg.type === "reset") { queue = []; papers = []; confetti = []; lastDone = null; log.innerHTML = ""; setAgents(msg.agents || []); title = msg.title || title; }
    else if (msg.type === "event") receive(msg.event);
    else if (msg.type === "events") msg.events.forEach(receive);
  });

  // ---- drawing ------------------------------------------------------------------------
  function px(x, y, w, h, c) { ctx.fillStyle = c; ctx.fillRect(Math.round(x) * S, Math.round(y) * S, w * S, h * S); }

  function drawRoom(now) {
    px(0, 0, W, 70, "#3D405B");                                     // back wall
    for (let x = 0; x < W; x += 16) px(x, 0, 1, 70, "#36394F");
    px(0, 70, W, H - 70, "#8D6E57");                                // floor
    for (let y = 70; y < H; y += 8) for (let x = (y / 8) % 2 ? 0 : 8; x < W; x += 16) px(x, y, 8, 8, "#80624D");
    px(0, 68, W, 3, "#2B2D42");
    // window with sky
    px(20, 12, 46, 30, "#2B2D42"); px(22, 14, 42, 26, "#7FB3D5"); px(42, 14, 2, 26, "#2B2D42"); px(22, 26, 42, 2, "#2B2D42");
    px(26 + (now / 400 % 30), 18, 8, 3, "#F2EAD6");
    // mission board
    px(W - 98, 10, 80, 38, "#F2EAD6"); px(W - 98, 10, 80, 3, "#E9A23B");
    ctx.fillStyle = "#14181F"; ctx.font = `bold ${5 * S}px monospace`; ctx.textAlign = "center";
    ctx.fillText("MISSION", (W - 58) * S, 24 * S);
    ctx.font = `${4 * S}px monospace`;
    wrapWords(title, 22, 2).forEach((line, i) => ctx.fillText(line, (W - 58) * S, (33 + i * 7) * S));
    // plant
    px(88, 52, 10, 16, "#C2552E"); px(86, 40, 4, 14, "#3E8E5A"); px(92, 36, 4, 18, "#4FA36D"); px(97, 42, 4, 12, "#3E8E5A");
  }

  function drawAgent(a, i, now) {
    const deskY = 108, baseY = 86;
    const typing = a.mode === "working" || a.mode === "tool";
    let jump = 0;
    const dt = now - a.jumpAt;
    if (dt >= 0 && dt < 600) jump = Math.round(Math.sin((dt / 600) * Math.PI) * 6);
    const bob = a.mode === "idle" ? Math.round(Math.sin(now / 500 + i) * 0.6) : 0;
    const y0 = baseY - jump + bob;
    // chair
    px(a.x + 4, y0 + 6, 20, 16, "#4A4E69");
    // body sprite (10 wide, drawn 2x)
    SPRITE.forEach((row, r) => [...row].forEach((ch, c) => {
      const col = ch === "H" ? a.hair : ch === "S" ? a.skin : ch === "E" ? "#14181F" : ch === "M" ? "#B5544A" : ch === "C" ? a.color : null;
      if (col) px(a.x + 4 + c * 2, y0 + r * 2, 2, 2, col);
    }));
    // desk
    px(a.x - 6, deskY, 40, 4, "#B07D4F"); px(a.x - 6, deskY + 4, 40, 2, "#8A5D38"); px(a.x - 4, deskY + 6, 3, 14, "#8A5D38"); px(a.x + 29, deskY + 6, 3, 14, "#8A5D38");
    // laptop (screen glows while working)
    const glow = typing ? (Math.floor(now / 160) % 2 ? "#4FD1BE" : "#7FE3D3") : a.mode === "done" ? "#9BD18B" : a.mode === "error" ? "#E07A5F" : "#5C677D";
    px(a.x + 8, deskY - 9, 14, 9, "#22223B"); px(a.x + 9, deskY - 8, 12, 7, glow); px(a.x + 6, deskY - 1, 18, 2, "#22223B");
    // hands typing
    if (typing) { const k = Math.floor(now / 120) % 2; px(a.x + 6 + k, deskY - 2, 3, 2, a.skin); px(a.x + 21 - k, deskY - 2, 3, 2, a.skin); }
    // name tag
    ctx.fillStyle = "#F2EAD6"; ctx.font = `bold ${4 * S}px monospace`; ctx.textAlign = "center";
    ctx.fillText(a.role.length > 16 ? a.role.slice(0, 15) + "…" : a.role, (a.x + 14) * S, (deskY + 27) * S);
    // shield (guardrail)
    if (a.shield && now < a.shieldUntil) {
      const c = a.shield === "pass" ? "#3E8E5A" : a.shield === "fail" ? "#C2552E" : "#E9A23B";
      const sx = a.x + 26, sy = y0 - 4;
      px(sx, sy, 9, 7, c); px(sx + 1, sy + 7, 7, 2, c); px(sx + 3, sy + 9, 3, 1, c);
      ctx.fillStyle = "#FBF9F4"; ctx.font = `bold ${6 * S}px monospace`; ctx.textAlign = "center";
      ctx.fillText(a.shield === "pass" ? "✓" : a.shield === "fail" ? "✗" : "?", (sx + 4.5) * S, (sy + 6.5) * S);
    }
    // bubble
    if (a.bubble && now < a.bubbleUntil) {
      ctx.font = `${4 * S}px monospace`;
      const text = a.bubble.length > 26 ? a.bubble.slice(0, 25) + "…" : a.bubble;
      const w = Math.ceil(ctx.measureText(text).width / S) + 6;
      const bx = Math.max(2, Math.min(W - w - 2, a.x + 14 - w / 2)), by = y0 - 16;
      px(bx, by, w, 10, "#FBF9F4"); px(bx, by, w, 1, "#14181F"); px(bx, by + 9, w, 1, "#14181F"); px(bx, by, 1, 10, "#14181F"); px(bx + w - 1, by, 1, 10, "#14181F");
      px(a.x + 13, by + 10, 3, 2, "#FBF9F4");
      ctx.fillStyle = "#14181F"; ctx.textAlign = "left"; ctx.fillText(text, (bx + 3) * S, (by + 7) * S);
    } else if (a.mode === "working" && Math.floor(now / 400) % 3 !== 0) {
      const dots = ".".repeat(1 + Math.floor(now / 300) % 3);
      ctx.fillStyle = "#F2EAD6"; ctx.font = `bold ${6 * S}px monospace`; ctx.textAlign = "left";
      ctx.fillText(dots, (a.x + 26) * S, (y0 - 2) * S);
    }
  }

  function drawPapers(now) {
    papers = papers.filter(p => now < p.t0 + p.dur + 50);
    papers.forEach(p => {
      const k = (now - p.t0) / p.dur;
      if (k < 0 || k > 1) return;
      const x = p.from.x + 14 + (p.to.x - p.from.x) * k, y = 96 - Math.sin(k * Math.PI) * 30;
      px(x - 4, y - 5, 8, 10, "#FBF9F4"); px(x - 3, y - 3, 6, 1, "#9AA5B1"); px(x - 3, y - 1, 6, 1, "#9AA5B1"); px(x - 3, y + 1, 4, 1, "#9AA5B1");
      if (p.label) { ctx.fillStyle = "#C2552E"; ctx.font = `bold ${7 * S}px monospace`; ctx.textAlign = "center"; ctx.fillText(p.label, x * S, (y - 7) * S); }
    });
  }

  function drawConfetti(now) {
    confetti = confetti.filter(c => now - c.t0 < 4000);
    confetti.forEach(c => { const t = (now - c.t0) / 1000; px(c.x + c.vx * t, c.y + c.vy * t, 2, 2, c.c); });
  }

  function frame() {
    if (!root.isConnected) return;               // stop when the cell is cleared
    const now = performance.now();
    while (queue.length && now >= nextShowAt) { apply(queue.shift()); nextShowAt = now + MIN_GAP; }
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    drawRoom(now);
    agents.forEach((a, i) => drawAgent(a, i, now));
    drawPapers(now);
    drawConfetti(now);
    requestAnimationFrame(frame);
  }

  setAgents(model.get("agents") || []);
  (model.get("history") || []).forEach(receive);
  requestAnimationFrame(frame);
}

export default { render };
