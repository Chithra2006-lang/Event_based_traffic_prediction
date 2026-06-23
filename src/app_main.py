"""Event Traffic Intelligence Platform - Multi-page Streamlit Application"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# Page configuration
st.set_page_config(
    page_title="Event Traffic Intelligence Platform",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme
st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background-color: #0f0f1e;
    }
    [data-testid="stSidebar"] {
        background-color: #1a1a2e;
    }
    .main {
        background-color: #0f0f1e;
    }
    h1, h2, h3 {
        color: #00d4ff;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
    .risk-critical {
        background-color: #d32f2f;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    .risk-high {
        background-color: #f57c00;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    .risk-medium {
        background-color: #fbc02d;
        color: black;
        padding: 10px;
        border-radius: 5px;
    }
    .risk-low {
        background-color: #388e3c;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if 'current_forecast' not in st.session_state:
    st.session_state.current_forecast = None
if 'current_event' not in st.session_state:
    st.session_state.current_event = None
if 'current_resources' not in st.session_state:
    st.session_state.current_resources = None

# Sidebar navigation
st.sidebar.title("🚦 Traffic Intelligence")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    [
        "📊 Dashboard",
        "📝 Event Planning",
        "📈 Congestion Forecast",
        "👥 Resource Allocation",
        "🛣️  Route Diversion",
        "📡 Live Monitoring",
            "📊 Analytics",
            "🧠 Post-Event Learning",
            "📋 Reports"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Event Traffic Intelligence Platform**\n\n"
    "AI-powered traffic forecasting and resource optimization for city events."
)

# Page routing
if page == "📊 Dashboard":
    from pages.dashboard import render_dashboard
    render_dashboard()
    
elif page == "📝 Event Planning":
    from pages.event_planning import render_event_planning
    render_event_planning()
    
elif page == "📈 Congestion Forecast":
    from pages.congestion_forecast import render_forecast
    render_forecast()
    
elif page == "👥 Resource Allocation":
    from pages.resource_allocation import render_resources
    render_resources()
    
elif page == "🛣️  Route Diversion":
    from pages.route_diversion import render_diversion
    render_diversion()
    
elif page == "📡 Live Monitoring":
    from pages.live_monitoring import render_monitoring
    render_monitoring()
    
elif page == "📊 Analytics":
    from pages.analytics import render_analytics
    render_analytics()
    
elif page == "🧠 Post-Event Learning":
    from pages.post_event_learning import render_post_event_learning
    render_post_event_learning()
    
elif page == "📋 Reports":
    from pages.reports import render_reports
    render_reports()
