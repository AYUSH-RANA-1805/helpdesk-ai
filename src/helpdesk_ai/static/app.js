const $ = (selector) => document.querySelector(selector);

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.remove("hidden");
  window.setTimeout(() => toast.classList.add("hidden"), 4500);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail || `Request failed with status ${response.status}`);
  }
  return response.json();
}

function percentage(value) {
  return `${Math.round(value * 100)}% confidence`;
}

function renderAnalysis(ticket) {
  $("#ticket-number").textContent = `#${ticket.id}`;
  for (const target of ["category", "priority", "sentiment"]) {
    $("#" + target).textContent = ticket[target].replaceAll("_", " ");
    $("#" + target + "-confidence").textContent = percentage(ticket.predictions[target].confidence);
  }
  $("#suggested-response").textContent = ticket.suggested_response;
  $("#related-document").textContent = ticket.related_document
    ? `Related documentation: ${ticket.related_document}`
    : "No related document found.";
  $("#analysis").classList.remove("hidden");
  $("#analysis").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderTickets(tickets) {
  const container = $("#ticket-list");
  if (!tickets.length) {
    container.innerHTML = '<p class="muted">No tickets yet.</p>';
    return;
  }
  container.innerHTML = tickets.map((ticket) => `
    <div class="ticket-item">
      <span class="ticket-id">#${ticket.id}</span>
      <div class="ticket-copy">
        <strong>${escapeHtml(ticket.text)}</strong>
        <span>${ticket.category.replaceAll("_", " ")} · ${ticket.sentiment} · ${ticket.status}</span>
      </div>
      <span class="badge ${ticket.priority}">${ticket.priority}</span>
    </div>`).join("");
}

function escapeHtml(value) {
  const element = document.createElement("div");
  element.textContent = value;
  return element.innerHTML;
}

async function loadHealth() {
  try {
    const health = await api("/health");
    const element = $("#health");
    element.textContent = `${health.status} · model ${health.model_version}`;
    element.classList.toggle("ok", health.status === "healthy");
  } catch (error) {
    $("#health").textContent = "system unavailable";
  }
}

async function loadTickets() {
  try {
    renderTickets(await api("/api/tickets?limit=20"));
  } catch (error) {
    showToast(error.message);
  }
}

$("#ticket-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button");
  button.disabled = true;
  button.textContent = "Analyzing…";
  try {
    const ticket = await api("/api/tickets", {
      method: "POST",
      body: JSON.stringify({ text: $("#ticket-text").value }),
    });
    renderAnalysis(ticket);
    await loadTickets();
  } catch (error) {
    showToast(error.message);
  } finally {
    button.disabled = false;
    button.textContent = "Analyze ticket";
  }
});

$("#assistant-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button");
  const answer = $("#assistant-answer");
  button.disabled = true;
  answer.textContent = "Selecting tools and retrieving evidence…";
  try {
    const result = await api("/api/assistant", {
      method: "POST",
      body: JSON.stringify({ question: $("#assistant-question").value }),
    });
    answer.innerHTML = `${escapeHtml(result.answer)}<span class="tool-trace">Tools: ${result.tools_used.join(", ")} · Sources: ${result.sources.join(", ") || "none"}</span>`;
  } catch (error) {
    answer.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

$("#refresh-tickets").addEventListener("click", loadTickets);
loadHealth();
loadTickets();
