const API_BASE =
    window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost"
        ? "http://127.0.0.1:8000"
        : "/api";

const chatForm = document.getElementById("chat-form");
const questionInput = document.getElementById("question-input");
const sendBtn = document.getElementById("send-btn");
const chatFeed = document.getElementById("chat-feed");
const clearChatBtn = document.getElementById("clear-chat-btn");
const sampleButtons = document.querySelectorAll(".sample-btn");

let chartCounter = 0;

function formatINR(num) {
    if (num >= 10000000) return "₹" + (num / 10000000).toFixed(2) + " Cr";
    if (num >= 100000) return "₹" + (num / 100000).toFixed(2) + " L";
    return "₹" + Number(num).toLocaleString("en-IN");
}

async function loadDashboardMetadata() {
    try {
        const res = await fetch(`${API_BASE}/metadata`);
        const data = await res.json();
        const kpis = data.kpis;

        document.getElementById("kpi-records").textContent = kpis.total_records.toLocaleString("en-IN");
        document.getElementById("kpi-orders").textContent = kpis.total_orders.toLocaleString("en-IN");
        document.getElementById("kpi-customers").textContent = kpis.total_customers.toLocaleString("en-IN");
        document.getElementById("kpi-revenue").textContent = kpis.total_revenue > 0 ? formatINR(kpis.total_revenue) : `${kpis.table_count} Tables`;

        const schemaAccordion = document.getElementById("schemaAccordion");
        document.getElementById("table-count-badge").textContent = `${data.schema.length} Tables`;
        schemaAccordion.innerHTML = "";

        data.schema.forEach((item, idx) => {
            const collapseId = `schemaTable_${idx}`;
            schemaAccordion.innerHTML += `
                <div class="accordion-item border border-secondary-subtle rounded mb-2 overflow-hidden">
                    <h2 class="accordion-header">
                        <button class="accordion-button collapsed py-2 px-3 small fw-semibold" type="button" data-bs-toggle="collapse" data-bs-target="#${collapseId}">
                            <span class="text-info me-auto">${item.table}</span>
                            <span class="badge bg-dark text-secondary border border-secondary-subtle ms-2">${item.rows.toLocaleString()}</span>
                        </button>
                    </h2>
                    <div id="${collapseId}" class="accordion-collapse collapse" data-bs-parent="#schemaAccordion">
                        <div class="accordion-body py-2 px-3 small text-secondary font-monospace">
                            ${item.columns.join("<br>")}
                        </div>
                    </div>
                </div>
            `;
        });
    } catch (err) {
        console.error("Failed to load metadata:", err);
    }
}

function formatText(text) {
    return text
        .replace(/&/g, "&")
        .replace(/</g, "<")
        .replace(/>/g, ">")
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\n/g, "<br>");
}

function buildTableHTML(columns, rows) {
    if (!columns || columns.length === 0 || !rows || rows.length === 0) return "";
    let html = '<div class="table-responsive mt-3"><table class="table table-dark table-hover table-bordered table-sm mb-0 small"><thead><tr>';
    columns.forEach(col => {
        html += `<th class="text-info">${col}</th>`;
    });
    html += "</tr></thead><tbody>";
    rows.forEach(row => {
        html += "<tr>";
        row.forEach(cell => {
            const displayVal = typeof cell === "number" ? cell.toLocaleString("en-IN") : (cell !== null ? cell : "");
            html += `<td>${displayVal}</td>`;
        });
        html += "</tr>";
    });
    html += "</tbody></table></div>";
    return html;
}

function downloadCSV(columns, rows) {
    const csvLines = [columns.join(",")];
    rows.forEach(row => {
        const escaped = row.map(val => {
            const str = val !== null ? String(val).replace(/"/g, '""') : "";
            return `"${str}"`;
        });
        csvLines.push(escaped.join(","));
    });
    const blob = new Blob([csvLines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `sql_analysis_${Date.now()}.csv`;
    link.click();
    URL.revokeObjectURL(url);
}

function renderAutoChart(canvasId, columns, rows) {
    if (!columns || columns.length < 2 || !rows || rows.length < 2 || rows.length > 25) return;

    const numericColIndexes = [];
    for (let c = 1; c < columns.length; c++) {
        if (rows.every(r => typeof r[c] === "number")) {
            numericColIndexes.push(c);
        }
    }
    if (numericColIndexes.length === 0) return;

    const labels = rows.map(r => String(r[0]));
    const colors = ["#38bdf8", "#34d399", "#818cf8", "#f59e0b"];
    const datasets = numericColIndexes.slice(0, 3).map((colIdx, i) => ({
        label: columns[colIdx],
        data: rows.map(r => r[colIdx]),
        backgroundColor: colors[i % colors.length] + "99",
        borderColor: colors[i % colors.length],
        borderWidth: 2,
        borderRadius: 6
    }));

    const isTimeSeries = /year|month|date|quarter/i.test(columns[0]);
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    new Chart(ctx, {
        type: isTimeSeries ? "line" : "bar",
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: "#cbd5e1" } }
            },
            scales: {
                x: { ticks: { color: "#94a3b8" }, grid: { color: "#1e293b" } },
                y: { ticks: { color: "#94a3b8" }, grid: { color: "#1e293b" } }
            }
        }
    });
}

function appendUserMessage(text) {
    const card = document.createElement("div");
    card.className = "card user-card shadow-sm";
    card.innerHTML = `<div class="card-body py-2 px-3">${text}</div>`;
    chatFeed.appendChild(card);
    chatFeed.scrollTop = chatFeed.scrollHeight;
}

function appendAIMessage(data) {
    const card = document.createElement("div");
    card.className = "card ai-card shadow-sm";

    let hasChart = data.columns && data.columns.length >= 2 && data.rows && data.rows.length >= 2 && data.rows.length <= 25 && data.rows.every(r => typeof r[1] === "number");
    const canvasId = `chart_${++chartCounter}`;

    let html = `<div class="card-body">
        <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="text-info fw-semibold small"><i class="bi bi-robot me-1"></i>Executive Summary</span>
            ${data.sql_query ? `<span class="badge bg-dark border border-secondary-subtle text-secondary">Verified in ${data.attempts || 1} attempt(s)</span>` : ""}
        </div>
        <div class="mb-3">${formatText(data.answer)}</div>
    `;

    if (hasChart) {
        html += `<div class="chart-wrapper mb-3"><canvas id="${canvasId}"></canvas></div>`;
    }

    if (data.sql_query) {
        const tableHTML = buildTableHTML(data.columns, data.rows);
        html += `
            <div class="d-flex flex-wrap gap-2 mb-2">
                <button class="btn btn-outline-info btn-sm copy-sql-btn"><i class="bi bi-clipboard me-1"></i>Copy SQL</button>
                ${data.rows && data.rows.length > 0 ? `<button class="btn btn-outline-success btn-sm export-csv-btn"><i class="bi bi-filetype-csv me-1"></i>Download CSV (${data.rows.length} rows)</button>` : ""}
            </div>
            <details class="p-2 bg-dark rounded border border-secondary-subtle" open>
                <summary class="small fw-semibold text-info" style="cursor:pointer;">SQL Query & Result Set</summary>
                <pre class="sql-block mt-2">${data.sql_query}</pre>
                ${tableHTML}
            </details>
        `;
    }

    html += `</div>`;
    card.innerHTML = html;
    chatFeed.appendChild(card);

    if (hasChart) {
        renderAutoChart(canvasId, data.columns, data.rows);
    }

    const copyBtn = card.querySelector(".copy-sql-btn");
    if (copyBtn) {
        copyBtn.addEventListener("click", () => {
            navigator.clipboard.writeText(data.sql_query);
            copyBtn.innerHTML = `<i class="bi bi-check2 me-1"></i>Copied!`;
            setTimeout(() => {
                copyBtn.innerHTML = `<i class="bi bi-clipboard me-1"></i>Copy SQL`;
            }, 2000);
        });
    }

    const csvBtn = card.querySelector(".export-csv-btn");
    if (csvBtn) {
        csvBtn.addEventListener("click", () => downloadCSV(data.columns, data.rows));
    }

    chatFeed.scrollTop = chatFeed.scrollHeight;
}

async function askQuestion(question) {
    appendUserMessage(question);
    questionInput.value = "";
    sendBtn.disabled = true;
    sendBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-1"></span>Analyzing...`;

    const loadingCard = document.createElement("div");
    loadingCard.className = "card ai-card shadow-sm";
    loadingCard.innerHTML = `
        <div class="card-body d-flex align-items-center gap-2 text-secondary">
            <div class="spinner-border spinner-border-sm text-info" role="status"></div>
            <span>Translating question to SQL and querying 100,000+ records...</span>
        </div>
    `;
    chatFeed.appendChild(loadingCard);
    chatFeed.scrollTop = chatFeed.scrollHeight;

    try {
        const response = await fetch(`${API_BASE}/ask`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question })
        });
        const data = await response.json();
        chatFeed.removeChild(loadingCard);
        appendAIMessage(data);
    } catch (err) {
        chatFeed.removeChild(loadingCard);
        appendAIMessage({ answer: "Connection error. Make sure server.py is running." });
    } finally {
        sendBtn.disabled = false;
        sendBtn.innerHTML = `Run Analysis <i class="bi bi-send-fill ms-1"></i>`;
        questionInput.focus();
    }
}

chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const question = questionInput.value.trim();
    if (question) askQuestion(question);
});

sampleButtons.forEach(btn => {
    btn.addEventListener("click", () => {
        const q = btn.getAttribute("data-q");
        if (!sendBtn.disabled) askQuestion(q);
    });
});

clearChatBtn.addEventListener("click", () => {
    chatFeed.innerHTML = "";
});

loadDashboardMetadata();