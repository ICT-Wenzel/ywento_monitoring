# app.py
import streamlit as st
from utils.auth_guard import _clear_session

st.set_page_config(page_title="Ywento Monitor", layout="wide")
st.logo("images/ywento.png", size="large")

login_page      = st.Page("views/login.py",     title="Login")
main_page       = st.Page("views/main.py",      title="Hauptmenü",  icon="🏠")
dashboard_page  = st.Page("views/dashboard.py", title="Dashboard",  icon="📊")
kunden_page     = st.Page("views/kunden.py",    title="Kunden",     icon="👥")
services_page   = st.Page("views/services.py",  title="Services",   icon="🔧")
aufgaben_page   = st.Page("views/aufgaben.py",  title="Aufgaben",   icon="✅")

def logout():
    _clear_session()
    st.rerun()

if st.session_state.get('supabase_token'):
    pg = st.navigation({
        "Übersicht":    [main_page, dashboard_page],
        "Verwaltung":   [kunden_page, services_page, aufgaben_page],
    })
else:
    pg = st.navigation([login_page])

pg.run()