const $ = id => document.getElementById(id);
const cropNames = ["rice","tomato","chilli"];
function setText(id, value, suffix="") { $(id).textContent = value === null || value === undefined ? "—" : `${value}${suffix}`; }
function render(data) {
  setText("temperature", data.temperature_c, "°C");
  setText("humidity", data.humidity_pct, "%");
  setText("battery", data.battery_pct, "%");
  setText("batteryPower", data.battery_pct, "%");
  setText("solarVoltage", data.solar_voltage_v, " V");
  $("powerState").textContent = data.battery_pct == null ? "Awaiting data" : "Telemetry received";
  let active = 0;
  cropNames.forEach(name => {
    const crop = data.crops?.[name] || {};
    const moisture = crop.soil_moisture_pct;
    if (moisture !== null && moisture !== undefined) active++;
    setText(name+"Moisture", moisture, "%");
    $(name+"Bar").style.width = `${moisture ?? 0}%`;
    const status = (crop.status || "UNCERTAIN").toUpperCase();
    const el = $(name+"Status");
    el.textContent = status;
    el.className = "status " + (status === "NORMAL" ? "normal" : status === "ALERT" ? "alert" : "uncertain");
    $(name+"AI").textContent = crop.ai_label || "Awaiting data";
  });
  $("activeNodes").textContent = `${active} / 3`;
  $("connectionText").textContent = data.device_connected ? "Device connected" : "Waiting for device";
  $("serverStatus").textContent = data.device_connected ? "Device telemetry received" : "Local server online · waiting for telemetry";
  $("lastUpdated").textContent = data.last_update ? "Updated " + new Date(data.last_update).toLocaleTimeString() : "No telemetry received yet";
  const alerts = Array.isArray(data.alerts) ? data.alerts : [];
  $("alertCount").textContent = `${alerts.length} ALERT${alerts.length === 1 ? "" : "S"}`;
  $("alertList").innerHTML = alerts.length ? alerts.map(a => `<div class="alert-item"><b>${escapeHtml(a.title || a.message || "Plant alert")}</b><small>${escapeHtml(a.time || "")}</small></div>`).join("") : "No alerts received. Device telemetry will appear here.";
}
function escapeHtml(value) { return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
async function refresh() {
  try {
    const response = await fetch(new URL("api/status", document.baseURI), {cache:"no-store"});
    if (!response.ok) throw new Error("Local API unavailable");
    render(await response.json());
  } catch (error) {
    $("serverStatus").textContent = "Cannot reach local API · check server";
    $("connectionText").textContent = "Server unavailable";
  }
}
$("refreshBtn").addEventListener("click", refresh);
refresh();
setInterval(refresh, 3000);
