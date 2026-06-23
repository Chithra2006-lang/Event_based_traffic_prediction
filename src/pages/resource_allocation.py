"""Resource Allocation page"""

from session_init import init_session_state
init_session_state()

"""Resource Allocation page"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go


def render_resources():
    """Render resource allocation page"""
    
    st.markdown("# 👥 Resource Allocation & Deployment")
    
    if not st.session_state.current_forecast:
        st.warning("⚠️ No forecast available. Please create an event forecast first.")
        return
    
    forecast = st.session_state.current_forecast
    
    st.markdown("### AI Recommendations for Resource Deployment")
    
    # Generate deployment recommendations based on congestion
    congestion = forecast.predicted_congestion_level
    intensity = congestion / 100
    
    zones_data = {
        'Zone A': {
            'officers': int(15 * intensity),
            'barricades': int(4 * intensity),
            'vehicles': int(2 * intensity),
            'emergency': max(1, int(intensity))
        },
        'Zone B': {
            'officers': int(10 * intensity),
            'barricades': int(3 * intensity),
            'vehicles': int(1 * intensity),
            'emergency': max(1, int(intensity * 0.5))
        },
        'Zone C': {
            'officers': int(8 * intensity),
            'barricades': int(2 * intensity),
            'vehicles': 1,
            'emergency': 0
        },
        'Zone D': {
            'officers': int(5 * intensity),
            'barricades': int(1 * intensity),
            'vehicles': 1,
            'emergency': 0
        }
    }
    
    # Summary metrics
    total_officers = sum(z['officers'] for z in zones_data.values())
    total_barricades = sum(z['barricades'] for z in zones_data.values())
    total_vehicles = sum(z['vehicles'] for z in zones_data.values())
    total_emergency = sum(z['emergency'] for z in zones_data.values())
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(label="👮 Total Officers", value=total_officers)
    
    with col2:
        st.metric(label="⛔ Barricades Required", value=total_barricades)
    
    with col3:
        st.metric(label="🚔 Traffic Vehicles", value=total_vehicles)
    
    with col4:
        st.metric(label="🚑 Emergency Units", value=total_emergency)
    
    st.markdown("---")
    
    # Zone-wise deployment table
    st.subheader("📋 Zone-wise Deployment Plan")
    
    deployment_df = pd.DataFrame({
        'Zone': list(zones_data.keys()),
        'Officers': [z['officers'] for z in zones_data.values()],
        'Barricades': [z['barricades'] for z in zones_data.values()],
        'Traffic Vehicles': [z['vehicles'] for z in zones_data.values()],
        'Emergency Units': [z['emergency'] for z in zones_data.values()],
        'Priority': ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
    })
    
    st.dataframe(deployment_df, width='stretch')
    
    st.markdown("---")
    
    # Recommended signal adjustments
    st.subheader("🚦 Signal Timing Adjustments")
    
    signal_adjustment = min(40, int(congestion / 2.5))
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            label="Green Light Duration Increase",
            value=f"{signal_adjustment}%",
            delta="Recommended adaptive timing"
        )
    
    with col2:
        st.info(
            f"⚙️ **Adjustment Details:**\n\n"
            f"• Update signal timing every: 2-3 minutes\n"
            f"• Priority corridors: Main Road, Central Avenue\n"
            f"• Adaptive timing: Based on real-time flow"
        )
    
    st.markdown("---")
    
    # Deployment visualization
    st.subheader("📊 Resource Distribution Chart")
    
    zones_list = list(zones_data.keys())
    officers = [zones_data[z]['officers'] for z in zones_list]
    barricades = [zones_data[z]['barricades'] for z in zones_list]
    vehicles = [zones_data[z]['vehicles'] for z in zones_list]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(name='Officers', x=zones_list, y=officers, marker_color='#667eea'))
    fig.add_trace(go.Bar(name='Barricades', x=zones_list, y=barricades, marker_color='#764ba2'))
    fig.add_trace(go.Bar(name='Vehicles', x=zones_list, y=vehicles, marker_color='#f093fb'))
    
    fig.update_layout(
        template='plotly_dark',
        height=400,
        barmode='group',
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, width='stretch', key='chart_resource_deployment')
    
    st.markdown("---")
    
    # Download deployment plan
    if st.button("📥 Download Deployment Plan (CSV)", width='stretch', key="btn_download_deployment_plan"):
        csv = deployment_df.to_csv(index=False)
        st.download_button(
            label="deployment_plan.csv",
            data=csv,
            file_name="deployment_plan.csv",
            mime="text/csv"
        )
# Call render function
render_resources()

