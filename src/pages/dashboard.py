"""Dashboard page"""

from session_init import init_session_state
init_session_state()

"""Dashboard page"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from map_utils import create_bangalore_india_map, create_bangalore_detailed_map
import streamlit_folium as stf


def render_dashboard():
    """Render main dashboard"""
    
    st.markdown("# 📊 Traffic Intelligence Dashboard")
    
    # ===== CRITICAL ALERT BANNER =====
    if st.session_state.get('forecast_generated', False):
        forecast = st.session_state.get('current_forecast', {})
        if hasattr(forecast, 'predicted_congestion_level'):
            congestion = forecast.predicted_congestion_level
            risk_level = forecast.risk_level.value if hasattr(forecast.risk_level, 'value') else str(forecast.risk_level)
            
            if congestion > 70 or 'CRITICAL' in str(risk_level):
                st.markdown("""
                <div style='background: linear-gradient(135deg, #d32f2f 0%, #b71c1c 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px; border-left: 5px solid #fff3e0;'>
                    <h3 style='color: white; margin: 0 0 10px 0;'>🚨 HIGH RISK EVENT DETECTED</h3>
                    <p style='color: white; margin: 5px 0; font-size: 0.95em;'>
                    <b>Predicted Congestion:</b> {:.0f}% | 
                    <b>Risk Level:</b> {} | 
                    <b>Action Required:</b> IMMEDIATE
                    </p>
                    <p style='color: white; margin: 5px 0; font-size: 0.9em;'>
                    <b>Recommended Actions:</b> Increase barricades by 30% • Activate Diversion Routes • Deploy Emergency Response
                    </p>
                </div>
                """.format(congestion, risk_level), unsafe_allow_html=True)
            elif congestion > 50 or 'HIGH' in str(risk_level):
                st.markdown("""
                <div style='background: linear-gradient(135deg, #f57c00 0%, #e65100 100%); padding: 15px; border-radius: 10px; margin-bottom: 15px; border-left: 5px solid #ffe0b2;'>
                    <h3 style='color: white; margin: 0 0 8px 0;'>⚠️ ELEVATED CONGESTION FORECAST</h3>
                    <p style='color: white; margin: 5px 0; font-size: 0.9em;'>Congestion: {:.0f}% | Risk: {} | Prepare contingency routes</p>
                </div>
                """.format(congestion, risk_level), unsafe_allow_html=True)
    
    # Top KPI Cards
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="🎯 Active Events",
            value="3",
            delta="↑ 1 this week"
        )
    
    with col2:
        st.metric(
            label="🔴 Congestion Zones",
            value="5",
            delta="High Alert"
        )
    
    with col3:
        st.metric(
            label="👮 Officers Required",
            value="42",
            delta="↑ 12 deployed"
        )
    
    with col4:
        st.metric(
            label="📈 Avg Traffic Increase",
            value="34.2%",
            delta="vs baseline"
        )
    
    with col5:
        st.metric(
            label="⚠️ Risk Areas",
            value="8",
            delta="Critical: 2"
        )
    
    st.markdown("---")
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Traffic Trend (Last 24h)")
        
        hours = list(range(24))
        traffic = [1500 + 200*np.sin(h/4) + np.random.randint(-200, 200) for h in hours]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hours, y=traffic,
            mode='lines+markers',
            name='Traffic Volume',
            line=dict(color='#00d4ff', width=3),
            fill='tozeroy',
            fillcolor='rgba(0, 212, 255, 0.2)'
        ))
        fig.update_layout(
            template='plotly_dark',
            height=300,
            margin=dict(l=0, r=0, t=0, b=0),
            hovermode='x unified'
        )
        st.plotly_chart(fig, width='stretch', key='dashboard_traffic_trend_chart')
    
    with col2:
        st.subheader("🎯 Congestion Forecast (Next 6h)")
        
        times = ['Now', '+1h', '+2h', '+3h', '+4h', '+5h', '+6h']
        congestion = [45, 52, 68, 75, 70, 58, 42]
        colors = ['green' if c < 30 else 'yellow' if c < 50 else 'orange' if c < 70 else 'red' for c in congestion]
        
        fig = go.Figure(data=[go.Bar(
            x=times,
            y=congestion,
            marker=dict(color=colors)
        )])
        fig.update_layout(
            template='plotly_dark',
            height=300,
            margin=dict(l=0, r=0, t=0, b=0),
            yaxis_title='Congestion Level (%)'
        )
        st.plotly_chart(fig, width='stretch', key='dashboard_congestion_forecast_chart')
    
    st.markdown("---")
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📍 Event Impact Comparison")
        
        events = ['Rally\n(Yesterday)', 'Festival\n(Last Week)', 'Sports\n(2 Weeks)']
        impact = [45, 62, 38]
        
        fig = px.bar(x=events, y=impact, color=impact, color_continuous_scale='Reds')
        fig.update_layout(
            template='plotly_dark',
            height=300,
            margin=dict(l=0, r=0, t=0, b=0),
            showlegend=False
        )
        st.plotly_chart(fig, width='stretch', key='dashboard_event_impact_comparison_chart')
    
    with col2:
        st.subheader("👥 Resource Allocation Summary")
        
        resources = ['Officers', 'Barricades', 'Vehicles', 'Emergency']
        allocated = [42, 15, 8, 3]
        
        fig = go.Figure(data=[go.Bar(
            y=resources,
            x=allocated,
            orientation='h',
            marker=dict(color=['#667eea', '#764ba2', '#f093fb', '#4facfe'])
        )])
        fig.update_layout(
            template='plotly_dark',
            height=300,
            margin=dict(l=0, r=0, t=0, b=0)
        )
        st.plotly_chart(fig, width='stretch', key='dashboard_resource_allocation_summary_chart')
    
    st.markdown("---")
    
    # Interactive Bangalore Map
    st.subheader("🗺️  Bangalore Traffic Intelligence Map")
    
    # Map view selection
    map_col1, map_col2 = st.columns(2)
    with map_col1:
        map_type = st.radio(
            "Map View:",
            ["India Overview (Bangalore Focus)", "Bangalore Street Level"],
            horizontal=True,
            key="map_view"
        )
    
    # Display selected map
    if map_type == "India Overview (Bangalore Focus)":
        st.info("📍 Red marker: Bangalore | Orange circle: 10km event zone | Blue markers: Other major cities")
        m = create_bangalore_india_map()
    else:
        st.info("📍 Colored zones: Bangalore traffic zones | Gray markers: Zone centers for traffic management")
        m = create_bangalore_detailed_map()
    
    # If forecast exists, add overlays and resource markers
    if st.session_state.get('forecast_generated') and hasattr(st.session_state.get('current_forecast'), 'predicted_congestion_level'):
        from map_utils import add_congestion_heatmap, add_resource_markers
        add_congestion_heatmap(m, st.session_state.current_forecast)
        add_resource_markers(m, st.session_state.current_forecast)

    # Display the map using streamlit-folium
    stf.folium_static(m, width=1200, height=600)
    
    st.markdown("---")
    
    # Recent Events Table
    st.subheader("📋 Recent Events")
    
    recent_events = pd.DataFrame({
        'Event Name': ['City Rally', 'Cultural Festival', 'Sports Championship'],
        'Type': ['Political Rally', 'Festival', 'Sports Event'],
        'Location': ['Downtown', 'Central Park', 'Stadium'],
        'Attendance': ['25,000', '18,500', '42,300'],
        'Risk Level': ['🟠 HIGH', '🟢 LOW', '🔴 CRITICAL'],
        'Status': ['Completed', 'Ongoing', 'Upcoming']
    })
    
    st.dataframe(recent_events, width='stretch')
# Call render function
render_dashboard()

