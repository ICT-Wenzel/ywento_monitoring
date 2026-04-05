# views/aufgaben.py
import streamlit as st
import pandas as pd
from utils.auth_guard import _get_supabase
from utils.api_client import (
    get_active_customers, get_customer_services,
    get_all_tasks, create_task, update_task, delete_task, complete_task,
    get_task_history
)

supabase = _get_supabase()

st.title("Ywento Monitor - Aufgaben")
st.caption("Übersicht und Verwaltung aller Aufgaben.")

# ─── Daten laden ─────────────────────────────────────────────────────────────
try:
    customers   = get_active_customers(supabase)
    all_tasks   = get_all_tasks(supabase)
except Exception as e:
    st.error(str(e))
    st.stop()

cust_map = {c["customer_id"]: c.get("short_name") or c["name"] for c in customers}

# ─── Sidebar Filter ───────────────────────────────────────────────────────────
with st.sidebar:
    st.subheader("Filter")
    status_filter = st.multiselect(
        "Status",
        options=["todo", "in_progress", "done", "overdue", "skipped"],
        default=["todo", "in_progress", "overdue"]
    )
    customer_filter = st.selectbox(
        "Kunde",
        options=["Alle"] + [c.get("short_name") or c["name"] for c in customers]
    )
    technician_filter = st.text_input("Techniker", placeholder="Name filtern...")

# ─── Tasks filtern ────────────────────────────────────────────────────────────
def get_customer_name_for_task(task):
    cs = task.get("customer_services") or {}
    if isinstance(cs, dict):
        return cust_map.get(cs.get("customer_id"), "—")
    return "—"

filtered_tasks = all_tasks

if status_filter:
    filtered_tasks = [t for t in filtered_tasks if t.get("current_status") in status_filter]

if customer_filter != "Alle":
    filtered_tasks = [t for t in filtered_tasks if get_customer_name_for_task(t) == customer_filter]

if technician_filter:
    filtered_tasks = [t for t in filtered_tasks
                      if technician_filter.lower() in (t.get("assigned_technician") or "").lower()]

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs([f"📋 Aufgaben ({len(filtered_tasks)})", "➕ Neue Aufgabe"])

# ═══════════════════════════════════════════════════════════════════
# TAB 1 – AUFGABEN LISTE
# ═══════════════════════════════════════════════════════════════════
with tab1:
    if not filtered_tasks:
        st.info("Keine Aufgaben für diesen Filter.")
    else:
        STATUS_COLORS = {
            "todo":         "🔵",
            "in_progress":  "🟡",
            "done":         "🟢",
            "overdue":      "🔴",
            "skipped":      "⚫",
        }

        for task in filtered_tasks:
            cs          = task.get("customer_services") or {}
            svc         = (cs.get("services") or {}) if isinstance(cs, dict) else {}
            cust_name   = cust_map.get(cs.get("customer_id"), "—") if isinstance(cs, dict) else "—"
            svc_name    = svc.get("name", "—") if isinstance(svc, dict) else "—"
            status_icon = STATUS_COLORS.get(task.get("current_status"), "⚪")
            due         = task.get("due_date", "")[:10] if task.get("due_date") else "—"

            with st.expander(
                f"{status_icon} **{task['title']}** — {cust_name} / {svc_name} — Fällig: {due}"
            ):
                col_info, col_actions = st.columns([3, 1])

                with col_info:
                    st.write(f"**Beschreibung:** {task.get('description') or '—'}")
                    st.write(f"**Status:** {task.get('current_status')}")
                    st.write(f"**Techniker:** {task.get('assigned_technician') or '—'}")
                    st.write(f"**Wiederkehrend:** {'Ja' if task.get('is_recurring') else 'Nein'} "
                             f"({task.get('recurrence_type', '—')})")
                    if task.get("last_completed_at"):
                        st.write(f"**Zuletzt erledigt:** {task['last_completed_at'][:10]}")

                with col_actions:
                    tid = task["task_id"]

                    # Status ändern
                    new_status = st.selectbox(
                        "Status setzen",
                        options=["todo", "in_progress", "done", "skipped", "overdue"],
                        index=["todo", "in_progress", "done", "skipped", "overdue"].index(
                            task.get("current_status", "todo")
                        ),
                        key=f"status_{tid}"
                    )
                    if st.button("Status speichern", key=f"save_status_{tid}", use_container_width=True):
                        try:
                            update_task(supabase, tid, current_status=new_status)
                            st.success("Status aktualisiert.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))

                    st.divider()

                    if st.button("✅ Abschliessen", key=f"complete_{tid}", use_container_width=True):
                        st.session_state[f"completing_{tid}"] = True

                    if st.button("✏️ Bearbeiten", key=f"edit_{tid}", use_container_width=True):
                        st.session_state["editing_task"] = tid

                    if st.button("🗑️ Löschen", key=f"del_{tid}", use_container_width=True):
                        st.session_state["confirm_del_task"] = tid

                # Abschliessen Dialog
                if st.session_state.get(f"completing_{tid}"):
                    with st.form(f"complete_form_{tid}"):
                        st.subheader("Aufgabe abschliessen")
                        note     = st.text_area("Notiz")
                        duration = st.number_input("Dauer (Minuten)", min_value=0, value=0)
                        c1, c2   = st.columns(2)
                        confirm  = c1.form_submit_button("Abschliessen", use_container_width=True)
                        cancel   = c2.form_submit_button("Abbrechen",    use_container_width=True)

                    if confirm:
                        try:
                            complete_task(supabase, tid, note, duration if duration > 0 else None)
                            st.session_state.pop(f"completing_{tid}", None)
                            st.success("Aufgabe abgeschlossen.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
                    if cancel:
                        st.session_state.pop(f"completing_{tid}", None)
                        st.rerun()

                # Bearbeiten Dialog
                if st.session_state.get("editing_task") == tid:
                    with st.form(f"edit_task_form_{tid}"):
                        st.subheader("Aufgabe bearbeiten")
                        new_title   = st.text_input("Titel *",          value=task["title"])
                        new_desc    = st.text_area("Beschreibung",       value=task.get("description") or "")
                        new_tech    = st.text_input("Techniker",         value=task.get("assigned_technician") or "")
                        new_due     = st.date_input("Fällig am",         value=None)
                        new_recur   = st.checkbox("Wiederkehrend",       value=task.get("is_recurring", False))
                        new_rtype   = st.selectbox(
                            "Intervall",
                            options=["manual", "daily", "weekly", "monthly", "quarterly", "yearly"],
                            index=["manual", "daily", "weekly", "monthly", "quarterly", "yearly"].index(
                                task.get("recurrence_type", "manual")
                            )
                        )
                        c1, c2  = st.columns(2)
                        save    = c1.form_submit_button("Speichern",  use_container_width=True)
                        cancel  = c2.form_submit_button("Abbrechen",  use_container_width=True)

                    if save:
                        try:
                            update_task(supabase, tid, new_title, new_desc, new_recur,
                                        new_rtype, str(new_due) if new_due else None, None, new_tech)
                            st.session_state.pop("editing_task", None)
                            st.success("Gespeichert.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
                    if cancel:
                        st.session_state.pop("editing_task", None)
                        st.rerun()

                # Löschen Bestätigung
                if st.session_state.get("confirm_del_task") == tid:
                    st.warning(f"Aufgabe **{task['title']}** wirklich löschen?")
                    c1, c2 = st.columns(2)
                    if c1.button("Ja, löschen", type="primary", key=f"confirm_del_{tid}"):
                        try:
                            delete_task(supabase, tid)
                            st.session_state.pop("confirm_del_task", None)
                            st.success("Gelöscht.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
                    if c2.button("Abbrechen", key=f"cancel_del_{tid}"):
                        st.session_state.pop("confirm_del_task", None)
                        st.rerun()

                # Historie anzeigen
                if st.button("📜 Historie", key=f"hist_{tid}", use_container_width=True):
                    st.session_state[f"show_hist_{tid}"] = not st.session_state.get(f"show_hist_{tid}", False)

                if st.session_state.get(f"show_hist_{tid}"):
                    try:
                        history = get_task_history(supabase, tid)
                        if history:
                            df = pd.DataFrame(history)
                            df["Abgeschlossen"] = pd.to_datetime(df["completed_at"]).dt.strftime("%d.%m.%Y %H:%M")
                            df = df.rename(columns={
                                "status_reached":   "Status",
                                "technician_note":  "Notiz",
                                "duration_minutes": "Dauer (min)",
                            })[["Status", "Abgeschlossen", "Dauer (min)", "Notiz"]]
                            st.dataframe(df, use_container_width=True, hide_index=True)
                        else:
                            st.info("Noch keine Historie.")
                    except Exception as e:
                        st.error(str(e))

# ═══════════════════════════════════════════════════════════════════
# TAB 2 – NEUE AUFGABE
# ═══════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Neue Aufgabe erstellen")

    # Erst Kunde wählen, dann Service
    cust_sel = st.selectbox(
        "Kunde *",
        options=["— Kunde wählen —"] + [c.get("short_name") or c["name"] for c in customers]
    )

    cust_services_list = []
    if cust_sel != "— Kunde wählen —":
        cust_obj = next((c for c in customers if (c.get("short_name") or c["name"]) == cust_sel), None)
        if cust_obj:
            try:
                cust_services_list = get_customer_services(supabase, cust_obj["customer_id"])
            except Exception as e:
                st.error(str(e))

    cs_options = {
        f"{(cs.get('services') or {}).get('name', '—')}": cs["customer_service_id"]
        for cs in cust_services_list
    }

    with st.form("new_task_form"):
        cs_sel          = st.selectbox("Service *", options=["— Service wählen —"] + list(cs_options.keys()))
        title           = st.text_input("Titel *")
        description     = st.text_area("Beschreibung")
        technician      = st.text_input("Techniker")
        due_date        = st.date_input("Fällig am", value=None)
        is_recurring    = st.checkbox("Wiederkehrend")
        recurrence_type = st.selectbox(
            "Intervall",
            options=["manual", "daily", "weekly", "monthly", "quarterly", "yearly"],
            disabled=not is_recurring
        )
        submitted = st.form_submit_button("Aufgabe erstellen", use_container_width=True)

    if submitted:
        if not title or cs_sel == "— Service wählen —":
            st.error("Titel und Service sind Pflicht.")
        else:
            try:
                create_task(
                    supabase,
                    customer_service_id=cs_options[cs_sel],
                    title=title,
                    description=description or None,
                    is_recurring=is_recurring,
                    recurrence_type=recurrence_type,
                    due_date=str(due_date) if due_date else None,
                    assigned_technician=technician or None,
                )
                st.success(f"Aufgabe '{title}' erstellt.")
                st.rerun()
            except Exception as e:
                st.error(str(e))