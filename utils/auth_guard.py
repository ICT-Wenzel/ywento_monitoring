# utils/auth_guard.py
import streamlit as st
from supabase import create_client, Client
import os
from dotenv import load_dotenv

load_dotenv()

@st.cache_resource
def _get_supabase() -> Client:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("ANON_KEY")
    if not url or not key:
        st.error("Supabase URL oder ANON_KEY fehlen.")
        st.stop()
    return create_client(url, key)

def _clear_session():
    for key in ['supabase_token', 'user', 'session']:
        st.session_state.pop(key, None)