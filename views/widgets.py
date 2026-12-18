"""VIEW HELPER: Bootstrap 5 + ES9 interactive staff workload snapshot."""
import json
import streamlit.components.v1 as components


def render_workload_widget(staff_df) -> None:
    records = json.dumps(staff_df.to_dict(orient="records"))
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="utf-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1" />
      <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
      <style>
        body {{
          background: transparent;
          font-family: 'Inter', system-ui, sans-serif;
          padding: 4px;
        }}
        .staff-card {{
          border: 1px solid #e2e8f0;
          border-radius: 12px;
          transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}
        .staff-card:hover {{
          transform: translateY(-2px);
          box-shadow: 0 8px 18px rgba(15, 23, 42, 0.08);
        }}
        .progress {{
          height: 8px;
          border-radius: 999px;
          background-color: #e2e8f0;
        }}
        .progress-bar {{
          transition: width 0.8s ease-out;
          border-radius: 999px;
        }}
        .filter-btn.active {{
          background-color: #1d4ed8 !important;
          color: #fff !important;
          border-color: #1d4ed8 !important;
        }}
      </style>
    </head>
    <body>
      <div class="d-flex flex-wrap justify-content-between align-items-center mb-2 gap-2">
        <span class="fw-semibold text-secondary small">LIVE TEAM WORKLOAD</span>
        <div class="btn-group btn-group-sm" id="dept-filters"></div>
      </div>
      <div class="row g-2" id="staff-grid"></div>

      <script>
        const staffData = {records};
        const departments = ["All", ...new Set(staffData.map(s => s.department))];
        const filterContainer = document.getElementById("dept-filters");
        const grid = document.getElementById("staff-grid");

        const badgeColor = (pct) => pct > 75 ? "bg-danger" : pct >= 55 ? "bg-warning" : "bg-success";

        const renderCards = (dept = "All") => {{
          const filtered = dept === "All"
            ? staffData
            : staffData.filter(s => s.department === dept);

          grid.innerHTML = filtered.map(person => {{
            const pct = Number(person.workload_percent) || 0;
            const status = pct > 75 ? "Overloaded — use backup" : "Available";
            return `
              <div class="col-12 col-sm-6 col-lg-4">
                <div class="card staff-card p-2 h-100 bg-white">
                  <div class="d-flex justify-content-between align-items-start mb-1">
                    <div>
                      <div class="fw-semibold text-dark small">${{person.name}}</div>
                      <div class="text-muted" style="font-size:0.75rem;">${{person.department}} • ${{person.years_experience}}y exp</div>
                    </div>
                    <span class="badge ${{badgeColor(pct)}}">${{pct}}%</span>
                  </div>
                  <div class="progress my-1">
                    <div class="progress-bar ${{badgeColor(pct)}}" style="width: 0%;" data-target="${{pct}}"></div>
                  </div>
                  <div class="text-muted mt-1" style="font-size:0.72rem;">${{status}}</div>
                </div>
              </div>
            `;
          }}).join("");

          // Trigger smooth bar animation after render
          requestAnimationFrame(() => {{
            document.querySelectorAll(".progress-bar").forEach(bar => {{
              bar.style.width = `${{bar.dataset.target}}%`;
            }});
          }});
        }};

        departments.forEach((dept, idx) => {{
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = `btn btn-outline-secondary filter-btn ${{idx === 0 ? "active" : ""}}`;
          btn.textContent = dept;
          btn.addEventListener("click", () => {{
            document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            renderCards(dept);
          }});
          filterContainer.appendChild(btn);
        }});

        renderCards("All");
      </script>
    </body>
    </html>
    """
    components.html(html, height=260, scrolling=True)
