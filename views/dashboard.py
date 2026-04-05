# views/dashboard.py
import streamlit as st
import pandas as pd
from collections import Counter
from utils.auth_guard import _get_supabase
from utils.api_client import get_dashboard_data

supabase = _get_supabase()

st.title("Ywento Monitor - Dashboard")
st.caption("Übersicht über alle wichtigen Informationen.")

# --- Daten laden ---
try:
    data = get_dashboard_data(supabase)
except Exception as e:
    st.error(str(e))
    st.stop()

customers       = data["customers"]
services        = data["services"]
tasks           = data["tasks"]
task_history    = data["task_history"]
cust_services   = data["cust_services"]

# --- Hilfsfunktion ---
def count_by(lst, key, value):
    return sum(1 for i in lst if i.get(key) == value)

# --- Berechnungen ---
total_customers     = len([c for c in customers if c.get("is_active")])
total_services      = len(services)
total_tasks         = len(tasks)
tasks_done          = count_by(tasks, "current_status", "done")
tasks_overdue       = count_by(tasks, "current_status", "overdue")
tasks_inprogress    = count_by(tasks, "current_status", "in_progress")
tasks_todo          = count_by(tasks, "current_status", "todo")
total_history       = len(task_history)
avg_duration        = (
    round(sum(h["duration_minutes"] for h in task_history if h.get("duration_minutes")) / total_history, 1)
    if total_history else 0
)

# --- KPI Zeile ---
st.subheader("Übersicht")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Aktive Kunden",      total_customers)
k2.metric("Services",           total_services)
k3.metric("Aufgaben Total",     total_tasks)
k4.metric("Überfällig",         tasks_overdue, delta=f"-{tasks_overdue}" if tasks_overdue else None, delta_color="inverse")
k5.metric("Ø Dauer (min)",      avg_duration)

st.divider()

# --- Task Status + Kunden Aktivität ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Aufgaben nach Status")
    status_data = {
        "Todo":             tasks_todo,
        "In Bearbeitung":   tasks_inprogress,
        "Erledigt":         tasks_done,
        "Überfällig":       tasks_overdue,
        "Übersprungen":     count_by(tasks, "current_status", "skipped"),
    }
    for label, count in status_data.items():
        pct = count / (total_tasks or 1)
        st.write(f"**{label}** — {count}")
        st.progress(pct)

with col2:
    st.subheader("Services pro Kunde (Top 10)")
    cust_count  = Counter(cs["customer_id"] for cs in cust_services)
    cust_map    = {c["customer_id"]: c.get("short_name") or c.get("name") for c in customers}
    top10       = cust_count.most_common(10)
    if top10:
        for cid, cnt in top10:
            label = cust_map.get(cid, cid)
            st.write(f"**{label}** — {cnt} Service(s)")
            st.progress(cnt / (top10[0][1] or 1))
    else:
        st.info("Noch keine Services zugewiesen.")

st.divider()

# --- Überfällige & offene Aufgaben ---
st.subheader("Überfällige & offene Aufgaben")
open_tasks = [t for t in tasks if t.get("current_status") in ("overdue", "todo", "in_progress")]

if open_tasks:
    df = pd.DataFrame(open_tasks)[
        ["title", "current_status", "due_date", "assigned_technician", "is_recurring"]
    ].rename(columns={
        "title":                "Aufgabe",
        "current_status":       "Status",
        "due_date":             "Fällig am",
        "assigned_technician":  "Techniker",
        "is_recurring":         "Wiederkehrend",
    })
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.success("Keine offenen Aufgaben – alles erledigt! 🎉")

st.divider()

# --- Letzte Erledigungen ---
st.subheader("Letzte Erledigungen")
if task_history:
    task_map            = {t["task_id"]: t["title"] for t in tasks}
    df_hist             = pd.DataFrame(task_history)
    df_hist["Aufgabe"]  = df_hist["task_id"].map(task_map)
    df_hist["Abgeschlossen"] = pd.to_datetime(df_hist["completed_at"]).dt.strftime("%d.%m.%Y %H:%M")
    df_hist = df_hist.rename(columns={
        "status_reached":   "Status",
        "technician_note":  "Notiz",
        "duration_minutes": "Dauer (min)",
    })[["Aufgabe", "Status", "Abgeschlossen", "Dauer (min)", "Notiz"]]
    st.dataframe(df_hist.head(20), use_container_width=True, hide_index=True)
else:
    st.info("Noch keine erledigten Aufgaben.")