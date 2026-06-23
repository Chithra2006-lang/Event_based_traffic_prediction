"""Session state initialization utility"""
import streamlit as st

def init_session_state():
    """Initialize all session state variables"""
    if 'current_forecast' not in st.session_state:
        st.session_state.current_forecast = None
    if 'current_event' not in st.session_state:
        st.session_state.current_event = None
    if 'current_resources' not in st.session_state:
        st.session_state.current_resources = None
    if 'page' not in st.session_state:
        st.session_state.page = "dashboard"
