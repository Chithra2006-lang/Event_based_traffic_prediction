"""Route Diversion page"""

from session_init import init_session_state
init_session_state()

"""Route Diversion page"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np


def render_diversion():
    """Render route diversion planner page"""
    
    st.markdown("# 🛣️  Route Diversion Planner")
    
    if not st.session_state.current_forecast:
        st.warning("⚠️ No forecast available. Please create an event forecast first.")
        return
    
    st.markdown("### Alternative Route Recommendations")
    
    # Generate sample diversion routes
    affected_roads = st.session_state.current_forecast.affected_road_segments
    
    diversion_routes = [
        {
            'id': 1,
            'name': 'North Bypass',
            'affected_roads': affected_roads,
            'blocked_roads': ['Main Road', 'Central Avenue'],
            'alternative_path': ['North Boulevard', 'Eastern Park', 'Harbor Road'],
            'original_time': 35,
            'diverted_time': 28,
            'time_savings': 7,
            'traffic_reduction': 35,
            'suitable_for': 'Large vehicles',
            'priority': 'HIGH'
        },
        {
            'id': 2,
            'name': 'South Circle',
            'affected_roads': affected_roads,
            'blocked_roads': ['Main Road'],
            'alternative_path': ['South Street', 'Market Road', 'Central Avenue'],
            'original_time': 35,
            'diverted_time': 32,
            'time_savings': 3,
            'traffic_reduction': 20,
            'suitable_for': 'Small & medium vehicles',
            'priority': 'MEDIUM'
        },
        {
            'id': 3,
            'name': 'Western Corridor',
            'affected_roads': ['Central Avenue'],
            'blocked_roads': ['Central Avenue'],
            'alternative_path': ['West End', 'Industrial Park', 'Highway Exit'],
            'original_time': 30,
            'diverted_time': 38,
            'time_savings': -8,
            'traffic_reduction': 15,
            'suitable_for': 'Buses, Heavy vehicles',
            'priority': 'LOW'
        }
    ]
    
    # Route overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Recommended Routes",
            value=len(diversion_routes),
            delta="3 options available"
        )
    
    with col2:
        avg_savings = sum(r['time_savings'] for r in diversion_routes) / len(diversion_routes)
        st.metric(
            label="Avg Time Savings",
            value=f"{avg_savings:.0f} min",
            delta="vs normal route"
        )
    
    with col3:
        avg_reduction = np.mean([r['traffic_reduction'] for r in diversion_routes])
        st.metric(
            label="Avg Traffic Reduction",
            value=f"{avg_reduction:.0f}%",
            delta="expected relief"
        )
    
    with col4:
        st.metric(
            label="Coverage Area",
            value="12.5 sq km",
            delta="downtown corridor"
        )
    
    st.markdown("---")
    
    # Detailed route cards
    for route in diversion_routes:
        
        priority_color = '🔴' if route['priority'] == 'HIGH' else '🟡' if route['priority'] == 'MEDIUM' else '🟢'
        
        with st.expander(f"{priority_color} **{route['name']}** - {route['suitable_for']}", expanded=True):
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    label="Original Travel Time",
                    value=f"{route['original_time']} min"
                )
            
            with col2:
                st.metric(
                    label="Diverted Travel Time",
                    value=f"{route['diverted_time']} min"
                )
            
            with col3:
                time_delta = route['time_savings']
                delta_indicator = f"✅ -{time_delta} min" if time_delta > 0 else f"⚠️ +{-time_delta} min"
                st.metric(
                    label="Time Difference",
                    value=f"{time_delta:+d} min",
                    delta=delta_indicator
                )
            
            st.markdown("#### Route Details")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Blocked Roads:**")
                for road in route['blocked_roads']:
                    st.write(f"• 🚫 {road}")
                
                st.markdown("**Expected Traffic Reduction:**")
                st.write(f"• {route['traffic_reduction']}% of normal volume")
            
            with col2:
                st.markdown("**Alternative Path:**")
                for i, road in enumerate(route['alternative_path'], 1):
                    st.write(f"{i}. {road}")
                
                st.markdown("**Suitable For:**")
                st.write(f"• {route['suitable_for']}")
            
            # Visual representation
            st.markdown("**Route Visualization:**")
            
            fig = go.Figure()
            
            # Example coordinates (would be real in production)
            blocked_lats = [40.75, 40.76]
            blocked_lons = [-74.00, -74.01]
            
            alt_lats = [40.74, 40.75, 40.76]
            alt_lons = [-74.02, -74.03, -74.02]
            
            fig.add_trace(go.Scattergeo(
                lon=blocked_lons,
                lat=blocked_lats,
                mode='lines+markers',
                name='Blocked Roads',
                line=dict(color='red', width=4),
                marker=dict(size=10, color='red')
            ))
            
            fig.add_trace(go.Scattergeo(
                lon=alt_lons,
                lat=alt_lats,
                mode='lines+markers',
                name='Alternative Route',
                line=dict(color='green', width=4, dash='dash'),
                marker=dict(size=10, color='green')
            ))
            
            fig.update_layout(
                template='plotly_dark',
                height=600,
                margin=dict(l=0, r=0, t=0, b=0),
                geo=dict(
                    projection_type='mercator',
                    center=dict(lat=40.755, lon=-74.01)
                )
            )
            
            st.plotly_chart(fig, use_container_width=True, key=f'route_chart_{route["id"]}')
            
            # Recommendations
            st.markdown("**Operational Recommendations:**")
            
            if route['priority'] == 'HIGH':
                st.success("✅ Recommended as PRIMARY diversion route")
            elif route['priority'] == 'MEDIUM':
                st.info("ℹ️ Recommended as SECONDARY diversion route")
            else:
                st.warning("⚠️ Only use if other routes saturated")
    
    st.markdown("---")
    
    # Summary table
    st.subheader("📊 Route Comparison Table")
    
    comparison_df = pd.DataFrame({
        'Route': [r['name'] for r in diversion_routes],
        'Original Time': [f"{r['original_time']} min" for r in diversion_routes],
        'New Time': [f"{r['diverted_time']} min" for r in diversion_routes],
        'Time Saved': [f"{r['time_savings']:+d} min" for r in diversion_routes],
        'Traffic Reduction': [f"{r['traffic_reduction']}%" for r in diversion_routes],
        'Priority': [r['priority'] for r in diversion_routes]
    })
    
    st.dataframe(comparison_df, width='stretch')
# Call render function
render_diversion()

