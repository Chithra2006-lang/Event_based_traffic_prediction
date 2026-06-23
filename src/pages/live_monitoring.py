"""Live Monitoring page"""

from session_init import init_session_state
init_session_state()

"""Live Monitoring page"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def render_monitoring():
    """Render live monitoring page"""
    
    st.markdown("# 📡 Live Traffic Monitoring")
    st.markdown("Real-time traffic metrics and incident alerts")
    
    # Refresh button
    col1, col2 = st.columns([0.9, 0.1])
    with col2:
        if st.button("🔄 Refresh", key="live_monitoring_refresh"):
            st.rerun()
    
    # Current metrics
    st.markdown("### Current Traffic Metrics")
    
    # Simulate live data
    current_time = datetime.now()
    current_volume = np.random.uniform(2000, 4500)
    current_speed = np.random.uniform(25, 45)
    current_congestion = np.random.uniform(35, 75)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🚗 Traffic Volume",
            value=f"{current_volume:.0f}",
            delta=f"+{np.random.randint(50, 300)} vehicles",
            delta_color="inverse"
        )
    
    with col2:
        st.metric(
            label="🏎️ Average Speed",
            value=f"{current_speed:.1f} km/h",
            delta=f"-{np.random.randint(2, 8)} km/h",
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            label="🚨 Congestion Index",
            value=f"{current_congestion:.1f}%",
            delta=f"+{np.random.randint(3, 12)}%",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            label="⏰ Last Updated",
            value=current_time.strftime("%H:%M:%S"),
            delta="just now"
        )
    
    st.markdown("---")
    
    # Real-time traffic feed
    col1, col2 = st.columns([0.7, 0.3])
    
    with col1:
        st.subheader("📊 Traffic Trend (Last 1 hour)")
        
        minutes = list(range(-60, 1))
        traffic_trend = [
            2500 + 1500 * np.sin(m / 20) + np.random.randint(-300, 300)
            for m in minutes
        ]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=minutes,
            y=traffic_trend,
            mode='lines',
            name='Traffic Volume',
            line=dict(color='#00d4ff', width=3),
            fill='tozeroy',
            fillcolor='rgba(0, 212, 255, 0.2)'
        ))
        
        fig.update_layout(
            template='plotly_dark',
            height=350,
            xaxis_title='Minutes ago',
            yaxis_title='Vehicles/hour',
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, width='stretch', key='chart_traffic_trend')
    
    with col1:
        st.subheader("🗺️  Zone Status Overview")
        
        zones_status = pd.DataFrame({
            'Zone': ['Zone A', 'Zone B', 'Zone C', 'Zone D', 'Zone E'],
            'Traffic': [4200, 3100, 2800, 2300, 1900],
            'Speed': [22, 31, 35, 38, 42],
            'Congestion': ['🔴 Critical', '🟠 High', '🟡 Moderate', '🟢 Normal', '🟢 Normal'],
            'Incidents': [2, 1, 0, 0, 0]
        })
        
        st.dataframe(zones_status, width='stretch')
    
    with col2:
        st.subheader("🚨 Incident Alerts")
        
        incidents = [
            ("🚗 Minor accident on Main Road", "15 min ago", "🟠 High"),
            ("🏗️  Construction slowdown on Central Ave", "8 min ago", "🟡 Medium"),
            ("🚦 Signal malfunction at intersection", "22 min ago", "🔴 Critical"),
            ("🚗 Multi-vehicle collision suspected", "45 min ago", "🔴 Critical"),
            ("📍 Heavy congestion building downtown", "3 min ago", "🟠 High")
        ]
        
        for incident, time, severity in incidents:
            st.write(f"{incident}")
            st.caption(f"{time} • {severity}")
            st.write("---")
    
    st.markdown("---")
    
    # Speed distribution
    st.subheader("📊 Speed Distribution by Zone")
    
    zones = ['Zone A', 'Zone B', 'Zone C', 'Zone D', 'Zone E']
    speeds = [22, 31, 35, 38, 42]
    
    fig = go.Figure(data=[
        go.Bar(y=zones, x=speeds, orientation='h', marker_color=speeds, marker_colorscale='RdYlGn')
    ])
    
    fig.update_layout(
        template='plotly_dark',
        height=300,
        xaxis_title='Average Speed (km/h)',
        showlegend=False
    )
    
    st.plotly_chart(fig, width='stretch', key='chart_speed_distribution')
    
    st.markdown("---")
    
    # Emergency response information
    st.subheader("🚑 Emergency Response Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Ambulances Deployed", value="3", delta="active")
    
    with col2:
        st.metric(label="Fire Trucks", value="2", delta="standby")
    
    with col3:
        st.metric(label="Police Units", value="12", delta="active")
    
    st.markdown("---")
    
    # Control center actions
    st.subheader("⚙️  Traffic Management Controls")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔴 Issue Emergency Alert", width='stretch', key="btn_emergency_alert"):
            st.success("✅ Emergency alert broadcasted")
    
    with col2:
        if st.button("🚦 Adjust Signal Timing", width='stretch', key="btn_adjust_signals"):
            st.success("✅ Signal timing updated")
    
    with col3:
        if st.button("📢 Send Diversion Notice", width='stretch', key="btn_send_diversion"):
            st.success("✅ Diversion notice sent to navigation apps")
# Call render function
render_monitoring()

