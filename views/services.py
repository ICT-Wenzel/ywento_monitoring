# views/services.py
import streamlit as st
from utils.auth_guard import _get_supabase
from utils.api_client import (
    get_services, get_service_categories,
    create_service, update_service, delete_service,
    create_service_category, update_service_category, delete_service_category
)

supabase = _get_supabase()

st.title("Ywento Monitor - Services")
st.caption("Verwaltung aller Dienstleistungen und Kategorien.")

# ─── Daten laden ─────────────────────────────────────────────────────────────
try:
    services    = get_services(supabase)
    categories  = get_service_categories(supabase)
except Exception as e:
    st.error(str(e))
    st.stop()

cat_map = {c["category_id"]: c["name"] for c in categories}
cat_options = {c["name"]: c["category_id"] for c in categories}

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["🔧 Services", "🗂️ Kategorien"])

# ═══════════════════════════════════════════════════════════════════
# TAB 1 – SERVICES
# ═══════════════════════════════════════════════════════════════════
with tab1:
    col_list, col_form = st.columns([3, 2])

    with col_form:
        # Edit-State prüfen
        editing = st.session_state.get("editing_service")

        if editing:
            st.subheader("Service bearbeiten")
            svc = next((s for s in services if s["service_id"] == editing), None)
            if svc:
                with st.form("edit_service_form"):
                    name        = st.text_input("Name *",          value=svc["name"])
                    description = st.text_area("Beschreibung",     value=svc.get("description") or "")
                    cat_name    = svc.get("service_categories", {}) or {}
                    current_cat = cat_name.get("name", "") if isinstance(cat_name, dict) else ""
                    cat_sel     = st.selectbox("Kategorie", options=["— keine —"] + list(cat_options.keys()),
                                               index=(list(cat_options.keys()).index(current_cat) + 1)
                                               if current_cat in cat_options else 0)
                    c1, c2 = st.columns(2)
                    save   = c1.form_submit_button("Speichern",  use_container_width=True)
                    cancel = c2.form_submit_button("Abbrechen",  use_container_width=True)

                if save:
                    try:
                        update_service(supabase, editing, name,
                                       cat_options.get(cat_sel) if cat_sel != "— keine —" else None,
                                       description)
                        st.session_state.pop("editing_service", None)
                        st.success("Gespeichert.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
                if cancel:
                    st.session_state.pop("editing_service", None)
                    st.rerun()
        else:
            st.subheader("Neuer Service")
            with st.form("new_service_form"):
                name        = st.text_input("Name *")
                description = st.text_area("Beschreibung")
                cat_sel     = st.selectbox("Kategorie", options=["— keine —"] + list(cat_options.keys()))
                submitted   = st.form_submit_button("Erstellen", use_container_width=True)

            if submitted:
                if not name:
                    st.error("Name ist Pflicht.")
                else:
                    try:
                        create_service(supabase, name,
                                       cat_options.get(cat_sel) if cat_sel != "— keine —" else None,
                                       description)
                        st.success(f"Service '{name}' erstellt.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))

    with col_list:
        st.subheader(f"Alle Services ({len(services)})")

        if not services:
            st.info("Noch keine Services vorhanden.")
        else:
            search = st.text_input("Suchen", placeholder="Service filtern...", label_visibility="collapsed")
            filtered = [s for s in services if search.lower() in s["name"].lower()] if search else services

            for svc in filtered:
                cat = svc.get("service_categories") or {}
                cat_name = cat.get("name", "—") if isinstance(cat, dict) else "—"
                with st.expander(f"**{svc['name']}** — {cat_name}"):
                    st.write(svc.get("description") or "Keine Beschreibung.")
                    c1, c2 = st.columns(2)
                    if c1.button("✏️ Bearbeiten", key=f"edit_svc_{svc['service_id']}", use_container_width=True):
                        st.session_state["editing_service"] = svc["service_id"]
                        st.rerun()
                    if c2.button("🗑️ Löschen", key=f"del_svc_{svc['service_id']}", use_container_width=True):
                        st.session_state["confirm_del_svc"] = svc["service_id"]

            # Lösch-Bestätigung
            if st.session_state.get("confirm_del_svc"):
                del_id  = st.session_state["confirm_del_svc"]
                del_svc = next((s for s in services if s["service_id"] == del_id), None)
                if del_svc:
                    st.warning(f"Service **{del_svc['name']}** wirklich löschen?")
                    c1, c2 = st.columns(2)
                    if c1.button("Ja, löschen", type="primary"):
                        try:
                            delete_service(supabase, del_id)
                            st.session_state.pop("confirm_del_svc", None)
                            st.success("Gelöscht.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
                    if c2.button("Abbrechen"):
                        st.session_state.pop("confirm_del_svc", None)
                        st.rerun()

# ═══════════════════════════════════════════════════════════════════
# TAB 2 – KATEGORIEN
# ═══════════════════════════════════════════════════════════════════
with tab2:
    col_list, col_form = st.columns([3, 2])

    with col_form:
        editing_cat = st.session_state.get("editing_category")

        if editing_cat:
            st.subheader("Kategorie bearbeiten")
            cat = next((c for c in categories if c["category_id"] == editing_cat), None)
            if cat:
                with st.form("edit_cat_form"):
                    name        = st.text_input("Name *",      value=cat["name"])
                    description = st.text_area("Beschreibung", value=cat.get("description") or "")
                    c1, c2 = st.columns(2)
                    save   = c1.form_submit_button("Speichern", use_container_width=True)
                    cancel = c2.form_submit_button("Abbrechen", use_container_width=True)

                if save:
                    try:
                        update_service_category(supabase, editing_cat, name, description)
                        st.session_state.pop("editing_category", None)
                        st.success("Gespeichert.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
                if cancel:
                    st.session_state.pop("editing_category", None)
                    st.rerun()
        else:
            st.subheader("Neue Kategorie")
            with st.form("new_cat_form"):
                name        = st.text_input("Name *")
                description = st.text_area("Beschreibung")
                submitted   = st.form_submit_button("Erstellen", use_container_width=True)

            if submitted:
                if not name:
                    st.error("Name ist Pflicht.")
                else:
                    try:
                        create_service_category(supabase, name, description)
                        st.success(f"Kategorie '{name}' erstellt.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))

    with col_list:
        st.subheader(f"Alle Kategorien ({len(categories)})")

        if not categories:
            st.info("Noch keine Kategorien vorhanden.")
        else:
            for cat in categories:
                svc_count = sum(1 for s in services
                                if (s.get("service_categories") or {}).get("name") == cat["name"])
                with st.expander(f"**{cat['name']}** — {svc_count} Service(s)"):
                    st.write(cat.get("description") or "Keine Beschreibung.")
                    c1, c2 = st.columns(2)
                    if c1.button("✏️ Bearbeiten", key=f"edit_cat_{cat['category_id']}", use_container_width=True):
                        st.session_state["editing_category"] = cat["category_id"]
                        st.rerun()
                    if c2.button("🗑️ Löschen", key=f"del_cat_{cat['category_id']}", use_container_width=True):
                        st.session_state["confirm_del_cat"] = cat["category_id"]

            if st.session_state.get("confirm_del_cat"):
                del_id  = st.session_state["confirm_del_cat"]
                del_cat = next((c for c in categories if c["category_id"] == del_id), None)
                if del_cat:
                    st.warning(f"Kategorie **{del_cat['name']}** wirklich löschen? Alle zugehörigen Services verlieren die Kategorie.")
                    c1, c2 = st.columns(2)
                    if c1.button("Ja, löschen", type="primary", key="confirm_del_cat_btn"):
                        try:
                            delete_service_category(supabase, del_id)
                            st.session_state.pop("confirm_del_cat", None)
                            st.success("Gelöscht.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
                    if c2.button("Abbrechen", key="cancel_del_cat_btn"):
                        st.session_state.pop("confirm_del_cat", None)
                        st.rerun()