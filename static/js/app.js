document.addEventListener("DOMContentLoaded", () => {
  const pageDate = document.documentElement.dataset.applicationDate;
  if (pageDate) {
    window.setInterval(async () => {
      if (document.hidden) return;
      try {
        const response = await fetch("/healthz", { cache: "no-store" });
        if (!response.ok) return;
        const status = await response.json();
        if (status.date && status.date !== pageDate) window.location.reload();
      } catch (_error) {
        // The page can still be used if the local date check is temporarily unavailable.
      }
    }, 60000);
  }

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (form.dataset.confirmed === "true") {
        delete form.dataset.confirmed;
        return;
      }
      event.preventDefault();
      const message = document.getElementById("confirmationMessage");
      const modalElement = document.getElementById("confirmationModal");
      const accept = document.getElementById("confirmationAccept");
      if (!message || !modalElement || !accept || typeof bootstrap === "undefined") return;
      message.textContent = form.dataset.confirm;
      const modal = bootstrap.Modal.getOrCreateInstance(modalElement);
      accept.onclick = () => {
        form.dataset.confirmed = "true";
        modal.hide();
        form.requestSubmit();
      };
      modal.show();
    });
  });

  document.querySelectorAll("[data-theme-preview]").forEach((button) => {
    button.addEventListener("click", () => {
      const theme = button.dataset.themePreview;
      document.documentElement.dataset.theme = theme;
      document.documentElement.dataset.bsTheme = theme;
      document.querySelectorAll("[data-theme-preview]").forEach((option) => {
        const selected = option.dataset.themePreview === theme;
        option.classList.toggle("selected", selected);
        option.setAttribute("aria-pressed", String(selected));
        const check = option.querySelector(".appearance-check");
        if (check) check.textContent = selected ? "✓" : "";
      });
    });
  });

  const mobileNav = document.getElementById("mobileNav");
  if (mobileNav && typeof bootstrap !== "undefined") {
    mobileNav.querySelectorAll(".side-link").forEach((link) => {
      link.addEventListener("click", () => {
        const menu = bootstrap.Offcanvas.getInstance(mobileNav);
        if (menu) menu.hide();
      });
    });
  }

  const goalType = document.getElementById("goal_type");
  const customUnitGroup = document.getElementById("custom-unit-group");
  const customUnit = document.getElementById("custom_unit");
  if (goalType && customUnitGroup) {
    const updateCustomUnit = () => {
      const custom = goalType.value === "CUSTOM";
      customUnitGroup.style.display = custom ? "block" : "none";
      if (customUnit) customUnit.required = custom;
    };
    goalType.addEventListener("change", updateCustomUnit);
    updateCustomUnit();
  }

  document.querySelectorAll("canvas[data-weekly-series]").forEach((canvas) => {
    if (typeof Chart === "undefined") return;
    let series;
    try {
      series = JSON.parse(canvas.dataset.weeklySeries);
    } catch (_error) {
      return;
    }
    const themeStyles = getComputedStyle(document.documentElement);
    const chartText = themeStyles.getPropertyValue("--chart-text").trim() || "#718096";
    const chartGrid = themeStyles.getPropertyValue("--chart-grid").trim() || "#edf0f4";
    const daysInSpanish = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
    const dayLabel = (isoDate) => {
      const [year, month, day] = isoDate.split("-").map(Number);
      return daysInSpanish[new Date(year, month - 1, day, 12).getDay()];
    };
    new Chart(canvas, {
      type: "bar",
      data: {
        labels: series.map((day) => dayLabel(day.date)),
        datasets: [{
          label: "Cumplimiento diario",
          data: series.map((day) => day.percent),
          backgroundColor: series.map((day) => day.has_logs ? "rgba(37,99,235,.78)" : "rgba(148,163,184,.25)"),
          borderColor: series.map((day) => day.has_logs ? "#2563eb" : "#cbd5e1"),
          borderWidth: 1,
          borderRadius: 7,
          maxBarThickness: 42,
          completed: series.map((day) => day.completed),
          totals: series.map((day) => day.total),
        }],
      },
      options: {
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: { backgroundColor: themeStyles.getPropertyValue("--surface").trim(), titleColor: themeStyles.getPropertyValue("--ink").trim(), bodyColor: themeStyles.getPropertyValue("--ink").trim(), borderColor: themeStyles.getPropertyValue("--line").trim(), borderWidth: 1, callbacks: { label: (context) => `${context.raw.toLocaleString("es-PY", { maximumFractionDigits: 0 })}% · Hábitos completados: ${context.dataset.completed[context.dataIndex]} de ${context.dataset.totals[context.dataIndex]}` } },
        },
        scales: {
          x: { grid: { display: false }, ticks: { color: chartText } },
          y: { beginAtZero: true, max: 100, title: { display: true, text: "Porcentaje de cumplimiento", color: chartText }, ticks: { color: chartText, callback: (value) => `${value.toLocaleString("es-PY", { maximumFractionDigits: 0 })}%` }, grid: { color: chartGrid } },
        },
      },
    });
  });
});
