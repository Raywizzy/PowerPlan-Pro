let loads = [
  { name: "Fridge", quantity: 1, watts: 150, hours: 8, priority: "essential" },
  { name: "Router", quantity: 1, watts: 18, hours: 8, priority: "essential" },
  { name: "Laptop", quantity: 2, watts: 65, hours: 6, priority: "important" },
  { name: "LED lights", quantity: 6, watts: 9, hours: 6, priority: "essential" },
  { name: "TV", quantity: 1, watts: 110, hours: 3, priority: "optional" },
  { name: "POS terminal", quantity: 1, watts: 35, hours: 8, priority: "essential" },
];

const fields = {
  battery: document.getElementById("battery"),
  inverter: document.getElementById("inverter"),
  dod: document.getElementById("dod"),
  solar: document.getElementById("solar"),
  outage: document.getElementById("outage"),
};

function calculate() {
  const outage = Number(fields.outage.value);
  const total = loads.reduce((sum, load) => sum + load.quantity * load.watts, 0);
  const essential = loads
    .filter((load) => load.priority === "essential")
    .reduce((sum, load) => sum + load.quantity * load.watts, 0);
  const requiredWh = loads.reduce(
    (sum, load) => sum + load.quantity * load.watts * Math.min(load.hours, outage),
    0,
  );
  const usableWh = Number(fields.battery.value) * Number(fields.dod.value) / 100;
  const solarWh = Math.min(Number(fields.solar.value) * outage, requiredWh);
  const runtime = (usableWh + solarWh) / Math.max(1, essential);
  const headroom = Number(fields.inverter.value) - total;
  const generatorCost = 0.75 * outage * 1.25;
  const gridCost = usableWh / 1000 * 0.32;
  const shed = loads.filter((load) => load.priority === "optional").map((load) => load.name);
  let recommendation = "Battery plan can cover the outage with current priorities.";
  let state = "covered";
  if (headroom < 0) {
    recommendation = "Reduce connected load before switching to inverter.";
    state = "danger";
  } else if (runtime < outage) {
    recommendation = "Shed optional loads and keep essential circuits online.";
    state = "warning";
  }
  return { outage, total, essential, requiredWh, usableWh, solarWh, runtime, headroom, generatorCost, gridCost, shed, recommendation, state };
}

function renderLoads() {
  const container = document.getElementById("loadRows");
  container.innerHTML = loads.map((load, index) => `
    <div class="load-row">
      <input class="load-name" data-index="${index}" data-field="name" value="${load.name}" />
      <input type="number" data-index="${index}" data-field="quantity" value="${load.quantity}" min="1" />
      <input type="number" data-index="${index}" data-field="watts" value="${load.watts}" min="1" />
      <input type="number" data-index="${index}" data-field="hours" value="${load.hours}" min="0" />
      <select data-index="${index}" data-field="priority">
        <option value="essential" ${load.priority === "essential" ? "selected" : ""}>Essential</option>
        <option value="important" ${load.priority === "important" ? "selected" : ""}>Important</option>
        <option value="optional" ${load.priority === "optional" ? "selected" : ""}>Optional</option>
      </select>
    </div>
  `).join("");
  container.querySelectorAll("input, select").forEach((input) => {
    input.addEventListener("input", (event) => {
      const index = Number(event.target.dataset.index);
      const field = event.target.dataset.field;
      loads[index][field] = ["name", "priority"].includes(field) ? event.target.value : Number(event.target.value);
      render();
    });
  });
}

function drawBarChart(canvas, labels, values, colors, suffix = "") {
  const ctx = canvas.getContext("2d");
  const ratio = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || canvas.width;
  const height = 300;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  ctx.scale(ratio, ratio);
  ctx.clearRect(0, 0, width, height);
  const max = Math.max(...values, 1);
  const plot = { x: 48, y: 20, w: width - 74, h: 220 };
  ctx.strokeStyle = "#d8e1ec";
  ctx.beginPath();
  ctx.moveTo(plot.x, plot.y);
  ctx.lineTo(plot.x, plot.y + plot.h);
  ctx.lineTo(plot.x + plot.w, plot.y + plot.h);
  ctx.stroke();
  labels.forEach((label, index) => {
    const barW = plot.w / labels.length - 28;
    const x = plot.x + 18 + index * (plot.w / labels.length);
    const h = (values[index] / max) * (plot.h - 24);
    const y = plot.y + plot.h - h;
    ctx.fillStyle = colors[index];
    ctx.fillRect(x, y, barW, h);
    ctx.fillStyle = "#102033";
    ctx.font = "13px Inter, sans-serif";
    ctx.fillText(label, x, plot.y + plot.h + 24);
    ctx.fillText(`${values[index].toFixed(2)}${suffix}`, x, y - 8);
  });
}

function renderCharts(result) {
  const byPriority = ["essential", "important", "optional"].map((priority) => {
    const watts = loads.filter((load) => load.priority === priority).reduce((sum, load) => sum + load.quantity * load.watts, 0);
    return (result.usableWh + result.solarWh) / Math.max(1, watts);
  });
  drawBarChart(document.getElementById("runtimeChart"), ["Essential", "Important", "Optional"], byPriority, ["#168a45", "#1769d2", "#c77700"], "h");
  drawBarChart(document.getElementById("costChart"), ["Grid recharge", "Generator"], [result.gridCost, result.generatorCost], ["#1769d2", "#d92d20"], "");
}

function renderTimeline(result) {
  document.getElementById("timeline").innerHTML = Array.from({ length: 12 }, (_, index) => {
    const hour = index + 1;
    const shed = hour > Math.ceil(result.runtime);
    return `<div class="slot ${shed ? "shed" : ""}">Hour ${hour}<br>${shed ? "Shed optional" : "Essentials on"}</div>`;
  }).join("");
}

function render() {
  const result = calculate();
  document.getElementById("outageLabel").textContent = `${result.outage} h`;
  document.getElementById("totalLoad").textContent = `${result.total.toFixed(0)} W`;
  document.getElementById("runtimeValue").textContent = `${result.runtime.toFixed(2)} h`;
  document.getElementById("usableBattery").textContent = `${(result.usableWh / 1000).toFixed(2)} kWh`;
  document.getElementById("headroom").textContent = `${result.headroom.toFixed(0)} W`;
  document.getElementById("recommendation").textContent = result.recommendation;
  document.getElementById("shedLoads").textContent = result.shed.join(", ") || "None";
  const badge = document.getElementById("planBadge");
  badge.textContent = result.state === "covered" ? "Covered" : result.state === "warning" ? "Tight" : "Overload";
  badge.className = result.state === "covered" ? "" : result.state;
  renderCharts(result);
  renderTimeline(result);
}

Object.values(fields).forEach((field) => field.addEventListener("input", render));
document.getElementById("addLoad").addEventListener("click", () => {
  loads.push({ name: "New load", quantity: 1, watts: 60, hours: 2, priority: "optional" });
  renderLoads();
  render();
});
window.addEventListener("resize", render);
renderLoads();
render();
