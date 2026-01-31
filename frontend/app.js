const API = "http://localhost:8000/api";

const $ = (id) => document.getElementById(id);

async function post(path, body) {
  const r = await fetch(API + path, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: body ? JSON.stringify(body) : null
  });
  const t = await r.text();
  return { status: r.status, text: t };
}

async function get(path) {
  const r = await fetch(API + path);
  const t = await r.text();
  return { status: r.status, text: t };
}

$("btnPurchase").onclick = async () => {
  const payload = {
    event_id: $("eventId").value,
    seat_number: Number($("seatNumber").value),
    email: $("email").value,
    amount: Number($("amount").value),
  };
  const res = await post("/purchase", payload);
  $("outPurchase").textContent = `HTTP ${res.status}\n${res.text}`;
  try {
    const json = JSON.parse(res.text);
    if (json.reservation_id) $("reservationId").value = json.reservation_id;
  } catch {}
};

$("btnGet").onclick = async () => {
  const rid = $("reservationId").value.trim();
  const res = await get(`/reservation/${rid}`);
  $("outGet").textContent = `HTTP ${res.status}\n${res.text}`;
};

// Chaos
$("invOn").onclick  = async () => $("outChaos").textContent = (await post("/chaos/inventory_crash/true")).text;
$("invOff").onclick = async () => $("outChaos").textContent = (await post("/chaos/inventory_crash/false")).text;

$("pay20").onclick  = async () => $("outChaos").textContent = (await post("/chaos/payment_latency/20")).text;
$("pay0").onclick   = async () => $("outChaos").textContent = (await post("/chaos/payment_latency/0")).text;

$("notiOn").onclick  = async () => $("outChaos").textContent = (await post("/chaos/notification_down/true")).text;
$("notiOff").onclick = async () => $("outChaos").textContent = (await post("/chaos/notification_down/false")).text;
