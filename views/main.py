# views/main.py
import streamlit as st
from utils.auth_guard import _get_supabase
from utils.api_client import get_dashboard_data

supabase = _get_supabase()
user = st.session_state.get('user')

# --- Header ---
st.title(f"Willkommen 👋")
st.caption(f"Eingeloggt als {user.email if user else '—'}")

st.divider()

# --- Schnellzugriff ---
st.subheader("Schnellzugriff")
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.page_link("views/dashboard.py",  label="📊 Dashboard",  use_container_width=True)
with c2:
    st.page_link("views/kunden.py",     label="👥 Kunden",     use_container_width=True)
with c3:
    st.page_link("views/services.py",   label="🔧 Services",   use_container_width=True)
with c4:
    st.page_link("views/aufgaben.py",   label="✅ Aufgaben",   use_container_width=True)

st.divider()

# --- Live KPIs ---
st.subheader("Übersicht")
try:
    data = get_dashboard_data(supabase)

    tasks           = data["tasks"]
    tasks_overdue   = sum(1 for t in tasks if t.get("current_status") == "overdue")
    tasks_todo      = sum(1 for t in tasks if t.get("current_status") == "todo")
    tasks_inprog    = sum(1 for t in tasks if t.get("current_status") == "in_progress")
    active_cust     = len([c for c in data["customers"] if c.get("is_active")])

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Aktive Kunden",      active_cust)
    k2.metric("Offene Aufgaben",    tasks_todo)
    k3.metric("In Bearbeitung",     tasks_inprog)
    k4.metric("Überfällig",         tasks_overdue,
              delta=f"-{tasks_overdue}" if tasks_overdue else None,
              delta_color="inverse")

except Exception as e:
    st.error(f"KPIs konnten nicht geladen werden: {e}")