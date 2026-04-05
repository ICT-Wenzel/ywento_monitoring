# views/kunden.py
import streamlit as st
import pandas as pd
from utils.auth_guard import _get_supabase
from utils.api_client import *

supabase = _get_supabase()

st.title("Ywento Monitor - Kunden Übersicht")
st.caption("Übersicht über alle Kunden und deren Informationen.")

# Kunden laden
try:
    customers = get_active_customers(supabase)
except Exception as e:
    st.error(str(e))
    st.stop()

# Sidebar
with st.sidebar:
    st.subheader("Kunden")
    if not customers:
        st.info("Keine Kunden gefunden.")
        selected = None
    else:
        selected = st.radio(
            label="Kunde auswählen",
            options=customers,
            format_func=lambda c: c["short_name"] or c["name"],
            label_visibility="collapsed"
        )

    st.divider()

    # Neuer Kunde
    with st.expander("➕ Neuer Kunde"):
        with st.form("new_customer_form"):
            name            = st.text_input("Name *")
            short_name      = st.text_input("Kürzel (z.B. ACME_CORP)")
            contact_person  = st.text_input("Kontaktperson")
            email           = st.text_input("E-Mail")
            submitted       = st.form_submit_button("Erstellen")

        if submitted:
            if not name:
                st.error("Name ist Pflicht.")
            else:
                try:
                    create_customer(supabase, name, short_name, contact_person, email)
                    st.success(f"Kunde '{name}' erstellt.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

# Hauptbereich
if not selected:
    st.info("Bitte einen Kunden in der Sidebar auswählen.")
    st.stop()

cid = selected["customer_id"]

# Kundendaten laden
try:
    cust_services   = get_customer_services(supabase, cid)
    cust_tasks      = get_customer_tasks(supabase, cid)
    cust_refs       = get_customer_references(supabase, cid)
except Exception as e:
    st.error(str(e))
    st.stop()

# --- Header ---
col_title, col_actions = st.columns([4, 1])
with col_title:
    st.header(selected["name"])
    if selected.get("short_name"):
        st.caption(f"Kürzel: {selected['short_name']}")

with col_actions:
    if st.button("✏️ Bearbeiten", use_container_width=True):
        st.session_state["editing_customer"] = True
    if st.button("🗑️ Deaktivieren", use_container_width=True):
        st.session_state["confirm_delete"] = True

# Bearbeiten Modal
if st.session_state.get("editing_customer"):
    with st.form("edit_customer_form"):
        st.subheader("Kunde bearbeiten")
        new_name    = st.text_input("Name",             value=selected.get("name", ""))
        new_short   = st.text_input("Kürzel",           value=selected.get("short_name", "") or "")
        new_contact = st.text_input("Kontaktperson",    value=selected.get("contact_person", "") or "")
        new_email   = st.text_input("E-Mail",           value=selected.get("email", "") or "")
        c1, c2      = st.columns(2)
        save        = c1.form_submit_button("Speichern", use_container_width=True)
        cancel      = c2.form_submit_button("Abbrechen", use_container_width=True)

    if save:
        try:
            update_customer(supabase, cid, new_name, new_short, new_contact, new_email)
            st.session_state.pop("editing_customer", None)
            st.success("Gespeichert.")
            st.rerun()
        except Exception as e:
            st.error(str(e))
    if cancel:
        st.session_state.pop("editing_customer", None)
        st.rerun()

# Löschen Bestätigung
if st.session_state.get("confirm_delete"):
    st.warning(f"Kunde **{selected['name']}** wirklich deaktivieren?")
    c1, c2 = st.columns(2)
    if c1.button("Ja, deaktivieren", type="primary"):
        try:
            delete_customer(supabase, cid, soft=True)
            st.session_state.pop("confirm_delete", None)
            st.success("Kunde deaktiviert.")
            st.rerun()
        except Exception as e:
            st.error(str(e))
    if c2.button("Abbrechen"):
        st.session_state.pop("confirm_delete", None)
        st.rerun()

st.divider()

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(["📋 Übersicht", "🔧 Services", "✅ Aufgaben", "🔗 Referenzen"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Kontaktdaten")
        st.write(f"**Kontaktperson:** {selected.get('contact_person') or '—'}")
        st.write(f"**E-Mail:** {selected.get('email') or '—'}")
        st.write(f"**Erstellt am:** {selected.get('created_at', '')[:10]}")
    with col2:
        st.subheader("Kennzahlen")
        tasks_open  = sum(1 for t in cust_tasks if t.get("current_status") in ("todo", "in_progress"))
        tasks_over  = sum(1 for t in cust_tasks if t.get("current_status") == "overdue")
        st.metric("Services",           len(cust_services))
        st.metric("Offene Aufgaben",    tasks_open)
        st.metric("Überfällig",         tasks_over, delta=f"-{tasks_over}" if tasks_over else None, delta_color="inverse")

with tab2:
    st.subheader("Gebuchte Services")
    if not cust_services:
        st.info("Keine Services zugewiesen.")
    else:
        for cs in cust_services:
            svc = cs.get("services") or {}
            cat = svc.get("service_categories") or {}
            with st.expander(f"**{svc.get('name', '—')}** — {cat.get('name', '—')}"):
                st.write(f"**Beschreibung:** {svc.get('description') or '—'}")
                st.write(f"**SLA:** {cs.get('sla_details') or '—'}")
                st.write(f"**Gültig von:** {cs.get('valid_from') or '—'} **bis:** {cs.get('valid_to') or 'offen'}")

with tab3:
    st.subheader("Aufgaben")
    if not cust_tasks:
        st.info("Keine Aufgaben vorhanden.")
    else:
        status_filter = st.multiselect(
            "Status filtern",
            options=["todo", "in_progress", "done", "overdue", "skipped"],
            default=["todo", "in_progress", "overdue"]
        )
        filtered = [t for t in cust_tasks if t.get("current_status") in status_filter]
        if filtered:
            df = pd.DataFrame(filtered)[[
                "title", "current_status", "due_date", "assigned_technician", "is_recurring", "recurrence_type"
            ]].rename(columns={
                "title":                "Aufgabe",
                "current_status":       "Status",
                "due_date":             "Fällig am",
                "assigned_technician":  "Techniker",
                "is_recurring":         "Wiederkehrend",
                "recurrence_type":      "Intervall",
            })
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Keine Aufgaben für diesen Filter.")

with tab4:
    st.subheader("Externe Referenzen")
    if not cust_refs:
        st.info("Keine Referenzen vorhanden.")
    else:
        for ref in cust_refs:
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.write(f"**{ref.get('label')}** — `{ref.get('ref_type') or '—'}`")
            with col_b:
                st.link_button("Öffnen", ref.get("url", "#"), use_container_width=True)