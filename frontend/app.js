let currentHours = 6.0;
let currentStartTime = "09:00";

const $ = (id) => document.getElementById(id);

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function setFeedback(msg, isError = false) {
  const el = $("formFeedback");
  el.textContent = msg;
  el.className = "feedback " + (isError ? "err" : "ok");
}

async function fetchDashboard() {
  const url = `/api/dashboard?hours=${encodeURIComponent(currentHours)}&start=${encodeURIComponent(currentStartTime)}`;
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) {
    setFeedback(data.error || "Failed to load dashboard.", true);
    return;
  }
  renderDashboard(data);
}

function renderDashboard(data) {
  const subjects = data.subjects || [];
  const schedule = data.schedule || [];
  const progress = data.progress || {};
  const weekly = data.weekly_plan || [];
  const comparison = data.algorithm_comparison || {};
  const rules = data.decision_rules || [];

  // KPI cards
  $("kpiSubjects").textContent = subjects.length;
  const activeTop = subjects.find((s) => s.days_remaining >= 0);
  $("kpiTopSubject").textContent = activeTop ? activeTop.name : "None";
  $("kpiTopScore").textContent = activeTop
    ? `Score: ${activeTop.priority_score}/100 (${activeTop.priority_level})`
    : "No active exams";
  $("kpiHours").textContent = `${progress.total_studied_hours ?? 0} / ${progress.total_target_hours ?? 0} h`;
  $("kpiCompletion").textContent = `${progress.overall_completion_pct ?? 0}% overall readiness`;
  $("kpiPlannedToday").textContent = `${progress.total_planned_today ?? 0} h`;

  renderRankingTable(subjects);
  renderSchedule(schedule);
  renderWeeklyForecast(weekly);
  renderProgressTab(progress, subjects);
  renderLogicTab(comparison, rules);
}

function renderRankingTable(subjects) {
  const tbody = $("rankingTableBody");
  if (!subjects.length) {
    tbody.innerHTML = `<tr><td colspan="8">No subjects added yet. Use the form on the left to add one.</td></tr>`;
    return;
  }

  tbody.innerHTML = subjects
    .map((s, idx) => {
      const b = s.score_breakdown || {};
      const daysText = s.days_remaining < 0 ? "Passed" : `${s.days_remaining}d`;
      return `
        <tr>
          <td><strong>#${idx + 1}</strong></td>
          <td>
            <strong>${escapeHtml(s.name)}</strong>
            <span class="sub-note">Exam: ${escapeHtml(s.exam_date)}</span>
          </td>
          <td>${daysText}</td>
          <td>${s.difficulty}/5</td>
          <td>${s.hours_studied} / ${s.target_hours}h</td>
          <td>
            <strong>${s.priority_score}</strong>/100
            <span class="sub-note">U:${b.urgency_points ?? 0} • D:${b.difficulty_points ?? 0} • G:${b.progress_gap_points ?? 0}</span>
          </td>
          <td>
            <span class="badge badge-${escapeHtml(s.priority_level)}">${escapeHtml(s.priority_level)}</span>
            <span class="sub-note">${escapeHtml(s.decision_reason)}</span>
          </td>
          <td>
            <div class="action-group">
              <button class="btn-mini" type="button" onclick="logStudyHour('${escapeHtml(s.subject_id)}', 1)">+1h</button>
              <button class="btn-mini btn-danger" type="button" onclick="deleteSubject('${escapeHtml(s.subject_id)}')">Del</button>
            </div>
          </td>
        </tr>
      `;
    })
    .join("");
}

function renderSchedule(schedule) {
  const box = $("scheduleTimeline");
  if (!schedule.length) {
    box.innerHTML = `<p class="helper-text">No active study blocks scheduled for today.</p>`;
    return;
  }

  box.innerHTML = schedule
    .map(
      (blk) => `
      <div class="timeline-item level-${escapeHtml(blk.priority_level)}">
        <div class="timeline-time">${escapeHtml(blk.start_time)} – ${escapeHtml(blk.end_time)}</div>
        <div class="timeline-main">
          <div class="timeline-title">
            ${escapeHtml(blk.subject_name)}
            <span class="badge badge-${escapeHtml(blk.priority_level)}">${escapeHtml(blk.priority_level)}</span>
          </div>
          <div class="timeline-tip">${escapeHtml(blk.focus_tip)}</div>
        </div>
        <div class="timeline-hrs">${blk.allocated_hours}h</div>
      </div>
    `
    )
    .join("");
}

function renderWeeklyForecast(weekly) {
  const grid = $("weeklyForecast");
  grid.innerHTML = weekly
    .map(
      (day) => `
      <div class="forecast-day">
        <h3>${escapeHtml(day.day_label)}</h3>
        ${
          day.allocations.length
            ? day.allocations
                .map(
                  (a) => `
              <div class="forecast-entry">
                <span>${escapeHtml(a.subject_name)}</span>
                <strong>${a.hours}h</strong>
              </div>
            `
                )
                .join("")
            : `<span class="sub-note">No active exams</span>`
        }
      </div>
    `
    )
    .join("");
}

function renderProgressTab(progress, subjects) {
  const insights = progress.insights || [];
  $("insightsList").innerHTML = insights.map((item) => `<li>${escapeHtml(item)}</li>`).join("");

  const records = progress.records || [];
  $("progressTableBody").innerHTML = records
    .map(
      (r) => `
      <tr>
        <td><strong>${escapeHtml(r.name)}</strong></td>
        <td>${r.hours_studied}h</td>
        <td>${r.target_hours}h</td>
        <td>${r.remaining_hours}h</td>
        <td>${r.completion_pct}%</td>
        <td>${r.planned_today}h</td>
        <td><span class="badge badge-${r.status === "On Track" ? "Low" : r.status === "In Progress" ? "Medium" : "Critical"}">${escapeHtml(r.status)}</span></td>
      </tr>
    `
    )
    .join("");

  renderSvgPriorityChart(subjects);
  renderSvgHoursChart(subjects);
}

function renderSvgPriorityChart(subjects) {
  const box = $("priorityChartBox");
  if (!subjects.length) {
    box.innerHTML = `<p class="helper-text">No data to chart.</p>`;
    return;
  }

  const colorMap = {
    Critical: "#dc2626",
    High: "#ea580c",
    Medium: "#2563eb",
    Low: "#16a34a",
    Completed: "#64748b",
  };

  const rowH = 38;
  const height = subjects.length * rowH + 30;
  const bars = subjects
    .map((s, i) => {
      const y = 16 + i * rowH;
      const barW = Math.max(4, (s.priority_score / 100) * 280);
      const fill = colorMap[s.priority_level] || "#4338ca";
      return `
        <text x="8" y="${y + 16}" font-size="12" fill="#0f172a" font-weight="600">${escapeHtml(s.name.slice(0, 18))}</text>
        <rect x="155" y="${y + 3}" width="${barW}" height="18" rx="4" fill="${fill}" />
        <text x="${162 + barW}" y="${y + 16}" font-size="12" fill="#334155" font-weight="700">${s.priority_score}</text>
      `;
    })
    .join("");

  box.innerHTML = `<svg viewBox="0 0 490 ${height}" width="100%" height="${height}">${bars}</svg>`;
}

function renderSvgHoursChart(subjects) {
  const box = $("hoursChartBox");
  if (!subjects.length) {
    box.innerHTML = `<p class="helper-text">No data to chart.</p>`;
    return;
  }

  const maxH = Math.max(10, ...subjects.map((s) => Math.max(s.target_hours, s.hours_studied)));
  const rowH = 42;
  const height = subjects.length * rowH + 40;
  const rows = subjects
    .map((s, i) => {
      const y = 26 + i * rowH;
      const tgtW = (s.target_hours / maxH) * 260;
      const actW = (s.hours_studied / maxH) * 260;
      return `
        <text x="8" y="${y + 14}" font-size="12" fill="#0f172a" font-weight="600">${escapeHtml(s.name.slice(0, 18))}</text>
        <rect x="155" y="${y}" width="${tgtW}" height="9" rx="3" fill="#cbd5e1" />
        <rect x="155" y="${y + 11}" width="${actW}" height="9" rx="3" fill="#4338ca" />
        <text x="${162 + Math.max(tgtW, actW)}" y="${y + 14}" font-size="11" fill="#334155">${s.hours_studied}/${s.target_hours}h</text>
      `;
    })
    .join("");

  const legend = `
    <rect x="155" y="4" width="12" height="8" fill="#cbd5e1" rx="2" />
    <text x="172" y="12" font-size="11" fill="#475569">Target</text>
    <rect x="230" y="4" width="12" height="8" fill="#4338ca" rx="2" />
    <text x="247" y="12" font-size="11" fill="#475569">Actual Studied</text>
  `;

  box.innerHTML = `<svg viewBox="0 0 490 ${height}" width="100%" height="${height}">${legend}${rows}</svg>`;
}

function renderLogicTab(comparison, rules) {
  const strategies = comparison.strategies || [];
  $("strategyGrid").innerHTML = strategies
    .map(
      (st, idx) => `
      <div class="strategy-card ${idx === 0 ? "chosen" : ""}">
        <h3>${escapeHtml(st.name)}</h3>
        <div class="sub-note"><strong>Top Pick:</strong> ${escapeHtml(st.top_subject)}</div>
        <ol>
          ${(st.order || []).map((name) => `<li>${escapeHtml(name)}</li>`).join("")}
        </ol>
        <p class="sub-note"><strong>Strength:</strong> ${escapeHtml(st.strength)}</p>
        <p class="sub-note"><strong>Limitation:</strong> ${escapeHtml(st.limitation)}</p>
      </div>
    `
    )
    .join("");

  $("rulesTableBody").innerHTML = rules
    .map(
      (r) => `
      <tr>
        <td><code>${escapeHtml(r.condition)}</code></td>
        <td>${escapeHtml(r.sub_condition)}</td>
        <td><span class="badge badge-${escapeHtml(r.outcome)}">${escapeHtml(r.outcome)}</span></td>
        <td>${escapeHtml(r.action)}</td>
      </tr>
    `
    )
    .join("");
}

window.logStudyHour = async (subjectId, delta) => {
  const res = await fetch("/api/log-hours", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subject_id: subjectId, hours: delta }),
  });
  if (res.ok) {
    setFeedback(`Logged +${delta}h study session.`);
    await fetchDashboard();
  }
};

window.deleteSubject = async (subjectId) => {
  const res = await fetch(`/api/subjects/${encodeURIComponent(subjectId)}`, { method: "DELETE" });
  if (res.ok) {
    setFeedback("Subject removed.");
    await fetchDashboard();
  }
};

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $(btn.dataset.tab).classList.add("active");
  });
});

$("budgetForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  currentHours = parseFloat($("availableHoursInput").value) || 6.0;
  currentStartTime = $("startTimeInput").value || "09:00";
  await fetchDashboard();
});

$("addSubjectForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: $("subjectName").value,
    exam_date: $("examDate").value,
    difficulty: parseInt($("difficulty").value, 10),
    hours_studied: parseFloat($("hoursStudied").value),
    target_hours: parseFloat($("targetHours").value),
  };

  const res = await fetch("/api/subjects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    setFeedback(data.error || "Could not add subject.", true);
    return;
  }
  $("addSubjectForm").reset();
  $("difficulty").value = "3";
  $("hoursStudied").value = "0";
  $("targetHours").value = "12";
  setFeedback(`Added "${data.subject.name}" successfully.`);
  await fetchDashboard();
});

$("resetSampleBtn").addEventListener("click", async () => {
  await fetch("/api/reset-sample", { method: "POST" });
  setFeedback("Sample dataset restored.");
  await fetchDashboard();
});

// Support ?tab=progressTab or ?tab=logicTab deep-links
const initialTab = new URLSearchParams(window.location.search).get("tab");
if (initialTab && $(initialTab)) {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
  const btn = document.querySelector(`.tab-btn[data-tab="${initialTab}"]`);
  if (btn) btn.classList.add("active");
  $(initialTab).classList.add("active");
}

// Initialize default exam date to 7 days from today
const defaultDt = new Date();
defaultDt.setDate(defaultDt.getDate() + 7);
$("examDate").value = defaultDt.toISOString().split("T")[0];

fetchDashboard();
