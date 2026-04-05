# views/login.py
import streamlit as st
from utils.auth_guard import _get_supabase
from gotrue.errors import AuthApiError

supabase = _get_supabase()

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.title("Ywento Monitor")
    st.subheader("Anmelden")

    email = st.text_input("E-Mail")
    password = st.text_input("Passwort", type="password")

    if st.button("Anmelden", use_container_width=True):
        try:
            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            if response.session:
                st.session_state['supabase_token'] = response.session.access_token
                st.session_state['session'] = response.session
                st.session_state['user'] = response.user
                st.rerun()  # ← nur das
        except AuthApiError as e:
            st.error(f"Login fehlgeschlagen: {e.message}")
        except Exception as e:
            st.error(f"Verbindungsfehler: {str(e)}")