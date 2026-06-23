"""Congestion Forecast page"""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from session_init import init_session_state
init_session_state()
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np


def render_forecast():
    """Render congestion forecast page"""
    
    st.markdown("# 📈 Congestion Forecast")
    
    if not st.session_state.current_forecast:
        st.warning("⚠️ No forecast available. Please create an event forecast first from Event Planning page.")
        return
    
    forecast = st.session_state.current_forecast
    
    st.markdown("### Forecast Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Congestion Score",
            value=f"{forecast.predicted_congestion_level:.1f}/100"
        )
    
    with col2:
        st.metric(
            label="Traffic Increase %",
            value=f"{forecast.traffic_increase_pct:.1f}%"
        )
    
    with col3:
        st.metric(
            label="Risk Level",
            value=forecast.risk_level.value
        )
    
    with col4:
        st.metric(
            label="Expected Delay",
            value=f"{forecast.expected_delay_minutes:.0f} min"
        )
    
    st.markdown("---")
    
    # Congestion over time
    st.subheader("⏱️  Congestion Level Timeline")
    
    hours = list(range(24))
    base_congestion = forecast.predicted_congestion_level
    congestion_timeline = [
        base_congestion * (0.6 + 0.4 * np.sin(h / 4) + np.random.rand() * 0.1) 
        for h in hours
    ]
    congestion_timeline = np.clip(congestion_timeline, 0, 100)
    
    fig = go.Figure()
    
    # Background zones
    fig.add_vrect(
        x0=0, x1=6, fillcolor="green", opacity=0.1, annotation_text="Low"
    )
    fig.add_vrect(
        x0=6, x1=12, fillcolor="yellow", opacity=0.1, annotation_text="Moderate"
    )
    fig.add_vrect(
        x0=12, x1=18, fillcolor="orange", opacity=0.1, annotation_text="High"
    )
    fig.add_vrect(
        x0=18, x1=24, fillcolor="red", opacity=0.1, annotation_text="Critical"
    )
    
    fig.add_trace(go.Scatter(
        x=hours,
        y=congestion_timeline,
        mode='lines+markers',
        name='Congestion Level',
        line=dict(color='#00d4ff', width=3),
        fill='tozeroy',
        fillcolor='rgba(0, 212, 255, 0.2)'
    ))
    
    fig.update_layout(
        template='plotly_dark',
        height=400,
        yaxis_title='Congestion Level (%)',
        xaxis_title='Hour of Day',
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, width='stretch', key='chart_congestion_timeline')
    
    st.markdown("---")
    
    # Affected roads
    st.subheader("🛣️  Affected Road Segments")
    
    # Build roads data
    affected_roads = forecast.affected_road_segments if forecast.affected_road_segments else ['Main Road', 'Central Avenue', 'Harbor Street']
    congestion_levels = [85, 72, 65] if len(affected_roads) >= 3 else [85] * len(affected_roads)
    traffic_volumes = [4200, 3800, 3200] if len(affected_roads) >= 3 else [4200] * len(affected_roads)
    avg_speeds = [20, 28, 35] if len(affected_roads) >= 3 else [20] * len(affected_roads)
    statuses = ['🔴 Critical', '🟠 High', '🟡 Moderate'] if len(affected_roads) >= 3 else ['🔴 Critical'] * len(affected_roads)
    
    roads_data = pd.DataFrame({
        'Road': affected_roads[:3],
        'Congestion Level': congestion_levels[:3],
        'Traffic Volume': traffic_volumes[:3],
        'Average Speed': avg_speeds[:3],
        'Status': statuses[:3]
    })
    
    st.dataframe(roads_data, width='stretch')
    
    st.markdown("---")
    
    # Traffic distribution
    st.subheader("📊 Traffic Distribution by Zone")
    
    zones = ['Zone A', 'Zone B', 'Zone C', 'Zone D']
    traffic_dist = [2800, 2300, 1600, 1100]
    
    fig = px.pie(
        values=traffic_dist,
        names=zones,
        color_discrete_sequence=['#667eea', '#764ba2', '#f093fb', '#4facfe']
    )
    
    fig.update_layout(template='plotly_dark', height=400)
    st.plotly_chart(fig, width='stretch', key='chart_traffic_distribution')
    
    st.markdown("---")
    
    # What-If Simulator
    st.subheader("🎮 What-If Simulator")
    st.markdown("Simulate different scenarios by adjusting attendance.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        base_attendance = st.session_state.current_event.expected_attendance if st.session_state.current_event else 10000
        what_if_attendance = st.slider(
            "What if attendance increases to:",
            min_value=int(base_attendance * 0.5),
            max_value=int(base_attendance * 2.5),
            value=base_attendance,
            step=1000,
            key="slider_whatif_attendance"
        )
    
    with col2:
        attendance_multiplier = what_if_attendance / base_attendance
        new_congestion = min(100, forecast.predicted_congestion_level * attendance_multiplier)
        
        st.metric(
            label="New Congestion Level",
            value=f"{new_congestion:.1f}/100",
            delta=f"+{(new_congestion - forecast.predicted_congestion_level):.1f}"
        )
    
    if what_if_attendance != base_attendance:
        st.info(
            f"📊 **Scenario Analysis:**\n\n"
            f"• Current Congestion: {forecast.predicted_congestion_level:.1f}\n"
            f"• Projected Congestion: {new_congestion:.1f}\n"
            f"• Additional Officers Needed: {max(0, int((what_if_attendance - base_attendance) / 5000))}\n"
            f"• Additional Barricades: {max(0, int((what_if_attendance - base_attendance) / 10000))}"
        )
# Call render function
render_forecast()

