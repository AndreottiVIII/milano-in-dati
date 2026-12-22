const TIP = document.createElement("div");
TIP.className = "tip"; TIP.setAttribute("role", "status"); document.body.appendChild(TIP);
function mostraTip(x, y, titolo, righe) {
  TIP.replaceChildren();
  if (titolo) { const t = document.createElement("div"); t.className = "tip-t"; t.textContent = titolo; TIP.appendChild(t); }
  righe.forEach(r => {
    const d = document.createElement("div"); d.className = "tip-r";
    if (r.c) { const k = document.createElement("span"); k.className = "tip-k"; k.style.background = r.c; d.appendChild(k); }
    const v = document.createElement("b"); v.textContent = r.v; d.appendChild(v);
    const l = document.createElement("span"); l.className = "tip-l"; l.textContent = " " + r.l; d.appendChild(l);
    TIP.appendChild(d);
  });
  TIP.style.display = "block";
  const w = TIP.offsetWidth, h = TIP.offsetHeight, vw = document.documentElement.clientWidth;
  let px = x + 12, py = y - h - 12;
  if (px + w > vw - 6) px = Math.max(6, x - w - 12);
  if (py < window.scrollY + 6) py = y + 16;
  TIP.style.left = px + "px"; TIP.style.top = py + "px";
}
function nascondiTip() { TIP.style.display = "none"; }
function agganciaTip(el, titolo, righe) {
  el.setAttribute("tabindex", "0"); el.style.cursor = "pointer"; el.style.outline = "none";
  el.setAttribute("aria-label", titolo + ": " + righe.map(r => r.v + " " + r.l).join(", "));
  const su = e => { el.classList.add("su"); mostraTip(e.pageX, e.pageY, titolo, righe); };
  el.addEventListener("pointermove", su);
  el.addEventListener("pointerdown", su);
  el.addEventListener("pointerleave", () => { el.classList.remove("su"); nascondiTip(); });
  el.addEventListener("focus", () => { const b = el.getBoundingClientRect(); el.classList.add("su");
    mostraTip(b.left + window.scrollX + b.width / 2, b.top + window.scrollY, titolo, righe); });
  el.addEventListener("blur", () => { el.classList.remove("su"); nascondiTip(); });
}
document.addEventListener("pointerdown", e => { if (!e.target.closest || !e.target.closest("[tabindex],.vicino")) nascondiTip(); });
function tabella(contenitore, intestazioni, righe, numeriche) {
  contenitore.replaceChildren();
  const det = document.createElement("details"); det.className = "tab";
  const s = document.createElement("summary"); s.textContent = "Tabella dei dati"; det.appendChild(s);
  const sc = document.createElement("div"); sc.className = "tabs";
  const t = document.createElement("table"); const tr = document.createElement("tr");
  intestazioni.forEach((h, i) => { const th = document.createElement("th"); th.textContent = h; if (numeriche.includes(i)) th.className = "n"; tr.appendChild(th); });
  t.appendChild(tr);
  righe.forEach(r => { const tr = document.createElement("tr");
    r.forEach((c, i) => { const td = document.createElement("td"); td.textContent = c; if (numeriche.includes(i)) td.className = "n"; tr.appendChild(td); });
    t.appendChild(tr); });
  sc.appendChild(t); det.appendChild(sc); contenitore.appendChild(det);
}
