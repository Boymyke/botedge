document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((b) => {
      b.className = "nav-item flex items-center gap-3 px-4 py-2.5 rounded-md text-sm font-medium text-left transition text-zinc-400 hover:text-zinc-100 hover:bg-zinc-900/50";
    });
    btn.className = "nav-item active flex items-center gap-3 px-4 py-2.5 rounded-md text-sm font-medium text-left transition bg-zinc-900 text-white border-l-4 border-indigo-500";
    
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.add("hidden");
      p.classList.remove("flex");
    });
    const tab = btn.getAttribute("data-tab");
    const targetPanel = document.getElementById(`panel-${tab}`);
    targetPanel.classList.remove("hidden");
    targetPanel.classList.add("flex");
    document.getElementById("tab-title").textContent = btn.textContent.trim();
    
    if (tab === "overview") loadOverviewStats();
    if (tab === "knowledge") loadDocuments();
    if (tab === "appointments") loadAppointments();
    if (tab === "calls") loadCalls();
    if (tab === "approvals") loadApprovals();
  });
});

async function loadAgent() {
  try {
    const res = await fetch("/api/agents");
    const agents = await res.json();
    if (agents && agents.length > 0) {
      const agent = agents[0];
      document.getElementById("agent-name").value = agent.name;
      document.getElementById("agent-voice").value = agent.voice_name;
      document.getElementById("agent-greeting").value = agent.greeting;
      document.getElementById("agent-prompt").value = agent.system_prompt;
      document.getElementById("save-agent-btn").setAttribute("data-id", agent.id);
    }
  } catch (err) {
    console.error("Failed to load agent settings:", err);
  }
}

document.getElementById("save-agent-btn").addEventListener("click", async () => {
  const btn = document.getElementById("save-agent-btn");
  const id = btn.getAttribute("data-id") || "1";
  const name = document.getElementById("agent-name").value;
  const voice = document.getElementById("agent-voice").value;
  const greeting = document.getElementById("agent-greeting").value;
  const prompt = document.getElementById("agent-prompt").value;

  btn.disabled = true;
  const originalHtml = btn.innerHTML;
  btn.innerHTML = '<span class="btn-loader"></span>Saving...';

  try {
    const res = await fetch(`/api/agents/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name,
        voice_name: voice,
        greeting,
        system_prompt: prompt
      })
    });
    const result = await res.json();
    if (result.updated) {
      alert("Settings saved successfully.");
    }
  } catch (err) {
    alert("Error saving settings.");
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalHtml;
  }
});

async function loadOverviewStats() {
  try {
    const resCalls = await fetch("/api/calls/stats");
    const stats = await resCalls.json();
    document.getElementById("stat-total-calls").textContent = stats.total || 0;
    document.getElementById("stat-duration").textContent = (stats.avg_duration || 0) + "s";
    
    const resDocs = await fetch("/api/knowledge");
    const docs = await resDocs.json();
    document.getElementById("stat-documents").textContent = docs.length || 0;

    const resApps = await fetch("/api/appointments");
    const apps = await resApps.json();
    document.getElementById("stat-appointments").textContent = apps.length || 0;
  } catch (err) {
    console.error("Failed to load overview stats:", err);
  }
}

async function loadDocuments() {
  try {
    const res = await fetch("/api/knowledge");
    const docs = await res.json();
    const tbody = document.getElementById("docs-list-tbody");
    tbody.innerHTML = "";
    if (docs.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="px-6 py-4 text-center text-zinc-500">No documents ingested yet.</td></tr>';
      return;
    }
    docs.forEach((doc) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td class="px-6 py-4 font-medium text-white">${doc.filename}</td>
        <td class="px-6 py-4 font-mono text-xs">${doc.file_type}</td>
        <td class="px-6 py-4">${(doc.file_size / 1024).toFixed(1)} KB</td>
        <td class="px-6 py-4">${doc.chunk_count}</td>
        <td class="px-6 py-4">
          <span class="px-2.5 py-0.5 text-xs rounded border border-emerald-900/50 bg-emerald-950/20 text-emerald-400">${doc.status}</span>
        </td>
        <td class="px-6 py-4 text-right">
          <button class="text-rose-500 hover:text-rose-400 text-xs font-semibold px-2 py-1 border border-rose-900/50 hover:border-rose-700 bg-rose-950/20 rounded" onclick="deleteDoc(${doc.id})">Delete</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error("Failed to load docs:", err);
  }
}

document.getElementById("upload-doc-btn").addEventListener("click", async () => {
  const btn = document.getElementById("upload-doc-btn");
  const fileInput = document.getElementById("knowledge-file-input");
  if (!fileInput.files || fileInput.files.length === 0) {
    alert("Select a file first.");
    return;
  }
  const file = fileInput.files[0];
  const formData = new FormData();
  formData.append("file", file);
  formData.append("agent_id", "1");

  btn.disabled = true;
  const originalHtml = btn.innerHTML;
  btn.innerHTML = '<span class="btn-loader"></span>Ingesting...';

  try {
    const res = await fetch("/api/knowledge/upload", {
      method: "POST",
      body: formData
    });
    const result = await res.json();
    if (result.status === "ready") {
      alert("File uploaded and vectorized successfully.");
      loadDocuments();
      loadOverviewStats();
    }
  } catch (err) {
    alert("Upload failed.");
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalHtml;
    fileInput.value = "";
  }
});

async function deleteDoc(id) {
  if (confirm("Delete document?")) {
    try {
      await fetch(`/api/knowledge/${id}`, { method: "DELETE" });
      loadDocuments();
      loadOverviewStats();
    } catch (err) {
      alert("Delete failed.");
    }
  }
}

async function loadAppointments() {
  try {
    const res = await fetch("/api/appointments");
    const apps = await res.json();
    const tbody = document.getElementById("appointments-list-tbody");
    tbody.innerHTML = "";
    if (apps.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="px-6 py-4 text-center text-zinc-500">No appointments booked yet.</td></tr>';
      return;
    }
    apps.forEach((app) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td class="px-6 py-4 font-medium text-white">${app.name}</td>
        <td class="px-6 py-4">${app.phone}</td>
        <td class="px-6 py-4">${app.date}</td>
        <td class="px-6 py-4 font-mono text-zinc-400">${app.time}</td>
        <td class="px-6 py-4 text-zinc-400">${app.notes || ""}</td>
        <td class="px-6 py-4 text-xs text-zinc-500">${app.created_at ? new Date(app.created_at).toLocaleDateString() : ""}</td>
        <td class="px-6 py-4 text-right">
          <button class="text-rose-500 hover:text-rose-400 text-xs font-semibold px-2 py-1 border border-rose-900/50 hover:border-rose-700 bg-rose-950/20 rounded" onclick="deleteAppointment(${app.id})">Delete</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error("Failed to load appointments:", err);
  }
}

async function deleteAppointment(id) {
  if (confirm("Cancel and delete this booked slot?")) {
    try {
      const res = await fetch(`/api/appointments/${id}`, { method: "DELETE" });
      const result = await res.json();
      if (result.deleted) {
        loadAppointments();
        loadOverviewStats();
      }
    } catch (err) {
      alert("Failed to delete appointment.");
    }
  }
}

async function loadCalls() {
  try {
    const res = await fetch("/api/calls");
    const calls = await res.json();
    const tbody = document.getElementById("calls-list-tbody");
    tbody.innerHTML = "";
    if (calls.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="px-6 py-4 text-center text-zinc-500">No calls logged yet.</td></tr>';
      return;
    }
    calls.forEach((call) => {
      const tr = document.createElement("tr");
      const shortSid = call.call_sid.substring(0, 12) + "...";
      
      let statusClass = "text-zinc-500 bg-zinc-900 border-zinc-800";
      if (call.status === "completed") statusClass = "text-emerald-400 bg-emerald-950/20 border-emerald-900/50";
      if (call.status === "active") statusClass = "text-indigo-400 bg-indigo-950/20 border-indigo-900/50";
      if (call.status === "missed") statusClass = "text-rose-400 bg-rose-950/20 border-rose-900/50";

      tr.innerHTML = `
        <td class="px-6 py-4 font-mono text-xs text-zinc-400">${shortSid}</td>
        <td class="px-6 py-4 text-white">${call.caller_number || "+15551112222"}</td>
        <td class="px-6 py-4 font-mono text-zinc-400 text-xs">${call.phone_number}</td>
        <td class="px-6 py-4 uppercase text-xs tracking-wider">${call.direction}</td>
        <td class="px-6 py-4 font-mono">${call.duration}s</td>
        <td class="px-6 py-4">
          <span class="px-2.5 py-0.5 border text-xs rounded ${statusClass}">${call.status}</span>
        </td>
        <td class="px-6 py-4 text-xs text-zinc-500">${new Date(call.created_at).toLocaleString()}</td>
        <td class="px-6 py-4 text-right">
          <button class="text-indigo-400 hover:text-indigo-300 text-xs font-semibold px-2.5 py-1.5 border border-indigo-900/50 hover:border-indigo-700 bg-indigo-950/20 rounded" onclick="viewTranscript(${call.id})">View Logs</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error("Failed to load calls:", err);
  }
}

async function viewTranscript(id) {
  try {
    const res = await fetch(`/api/calls/${id}`);
    const details = await res.json();
    const container = document.getElementById("transcript-content");
    container.innerHTML = "";
    
    if (!details.transcripts || details.transcripts.length === 0) {
      container.innerHTML = '<div class="text-center text-zinc-500 text-sm py-8">No messages recorded in this session.</div>';
    } else {
      details.transcripts.forEach((t) => {
        const isUser = t.speaker.toLowerCase() === "user";
        const bubble = document.createElement("div");
        
        if (isUser) {
          bubble.className = "self-end bg-zinc-800 text-zinc-100 rounded-lg px-4 py-3 text-xs max-w-[80%] border border-zinc-700";
          bubble.innerHTML = `<strong class="block text-[10px] text-zinc-400 uppercase tracking-wider mb-1">User</strong><div>${t.text}</div>`;
        } else {
          bubble.className = "self-start bg-zinc-900 text-zinc-100 rounded-lg px-4 py-3 text-xs max-w-[80%] border border-zinc-800";
          bubble.innerHTML = `<strong class="block text-[10px] text-indigo-400 uppercase tracking-wider mb-1">Agent</strong><div>${t.text}</div>`;
        }
        container.appendChild(bubble);
      });
    }
    
    document.getElementById("transcript-modal").classList.remove("hidden");
  } catch (err) {
    alert("Failed to load transcript.");
  }
}

function closeTranscriptModal() {
  document.getElementById("transcript-modal").classList.add("hidden");
}

async function loadApprovals() {
  const tbody = document.getElementById("approvals-list-tbody");
  tbody.innerHTML = '<tr><td colspan="5" class="px-6 py-4 text-center text-zinc-500">No pending handoffs found.</td></tr>';
}

loadAgent();
loadOverviewStats();
