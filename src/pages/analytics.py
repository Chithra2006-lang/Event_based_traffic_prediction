"""Analytics page"""

from session_init import init_session_state
init_session_state()

"""Analytics page"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np


def render_analytics():
    """Render analytics page"""
    
    st.markdown("# 📊 Historical Analytics & Trends")
    st.markdown("Traffic pattern analysis and prediction accuracy metrics")
    
    # Time period selector
    col1, col2, col3 = st.columns(3)
    
    with col1:
        time_range = st.selectbox(
            "Time Period",
            ["Last 7 Days", "Last 30 Days", "Last 90 Days", "Last Year"],
            key="sel_time_range"
        )
    
    with col2:
        zone = st.selectbox(
            "Zone Filter",
            ["All Zones", "Zone A", "Zone B", "Zone C", "Zone D", "Zone E"],
            key="sel_zone"
        )
    
    with col3:
        metric = st.selectbox(
            "Metric",
            ["Congestion", "Traffic Volume", "Average Speed", "Incidents"],
            key="sel_metric"
        )
    
    st.markdown("---")
    
    # Key analytics metrics
    st.subheader("📈 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Avg Daily Congestion",
            value="52.3%",
            delta="-3.2% vs previous period"
        )
    
    with col2:
        st.metric(
            label="Peak Hour Traffic",
            value="4,850 vehicles",
            delta="+2.1% growth"
        )
    
    with col3:
        st.metric(
            label="Prediction Accuracy",
            value="87.5%",
            delta="+1.2% improvement"
        )
    
    with col4:
        st.metric(
            label="Total Incidents",
            value="142",
            delta="-12 vs previous month"
        )
    
    st.markdown("---")
    
    # Additional requested charts
    st.subheader("📊 Events by Type")
    events_df = pd.DataFrame({
        'Event Type': ['Festival', 'Rally', 'Sports', 'Construction', 'Parade'],
        'Count': [24, 12, 8, 15, 5]
    })
    fig_events = px.pie(events_df, names='Event Type', values='Count', hole=0.4)
    fig_events.update_layout(template='plotly_dark', height=300)
    st.plotly_chart(fig_events, use_container_width=True)

    st.subheader("🔧 Resource Usage by Event Type")
    resource_df = pd.DataFrame({
        'Event Type': ['Festival', 'Rally', 'Sports', 'Construction'],
        'Officers': [50, 30, 25, 20],
        'Barricades': [20, 12, 10, 8]
    })
    fig_resources = go.Figure()
    fig_resources.add_trace(go.Bar(x=resource_df['Event Type'], y=resource_df['Officers'], name='Officers'))
    fig_resources.add_trace(go.Bar(x=resource_df['Event Type'], y=resource_df['Barricades'], name='Barricades'))
    fig_resources.update_layout(barmode='group', template='plotly_dark', height=360, xaxis_title='Event Type')
    st.plotly_chart(fig_resources, use_container_width=True)

    st.subheader("⚠️ High Risk Zones")
    zones_df = pd.DataFrame({
        'Zone': ['Zone A', 'Zone B', 'Zone C', 'Zone D', 'Zone E'],
        'Risk Score': [9.2, 7.5, 8.1, 5.3, 6.0]
    })
    fig_zones = px.bar(zones_df, x='Zone', y='Risk Score', color='Risk Score', color_continuous_scale='Reds')
    fig_zones.update_layout(template='plotly_dark', height=300)
    st.plotly_chart(fig_zones, use_container_width=True)

    st.markdown("---")
    
    # Congestion patterns
    st.subheader("🔴 Most Congested Areas")
    
    congestion_areas = pd.DataFrame({
        'Area': ['Downtown', 'Airport Road', 'Central Avenue', 'North Bypass', 'Market Square'],
        'Avg Congestion': [68, 62, 58, 45, 52],
        'Peak Hours': ['14:00-16:00', '07:00-09:00', '17:00-19:00', '12:00-14:00', '18:00-20:00'],
        'Improvement': ['-3.2%', '+1.8%', '-5.1%', '+0.5%', '-2.3%']
    })
    
    st.dataframe(congestion_areas, width='stretch')
    
    st.markdown("---")
    
    # Congestion Trend (time vs congestion)
    st.subheader("📈 Congestion Trend")
    dates = pd.date_range(end=pd.Timestamp.today(), periods=30)
    congestion_trend = [
        45 + 20 * np.sin(i / 5.0) + np.random.randint(-4, 4) for i in range(30)
    ]
    congestion_trend = np.clip(congestion_trend, 0, 100)
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=dates,
        y=congestion_trend,
        mode='lines+markers',
        name='Congestion %',
        line=dict(color='#ff6b6b', width=2)
    ))
    fig_trend.update_layout(template='plotly_dark', height=350, xaxis_title='Date', yaxis_title='Congestion Level (%)')
    st.plotly_chart(fig_trend, use_container_width=True)

    # Traffic Forecast Timeline (hourly congestion prediction)
    st.subheader("🕒 Traffic Forecast Timeline (Hourly)")
    hours = list(range(24))
    hourly_pred = [30 + 40 * np.sin(h / 6.0) + np.random.randint(-3, 3) for h in hours]
    hourly_pred = np.clip(hourly_pred, 0, 100)
    fig_forecast = go.Figure()
    fig_forecast.add_trace(go.Scatter(
        x=hours,
        y=hourly_pred,
        mode='lines+markers',
        name='Predicted Congestion',
        line=dict(color='#f39c12', width=3)
    ))
    fig_forecast.update_layout(template='plotly_dark', height=300, xaxis_title='Hour', yaxis_title='Predicted Congestion (%)')
    st.plotly_chart(fig_forecast, use_container_width=True)

    # Congestion by hour
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("⏰ Congestion by Hour of Day")
        
        hours = list(range(24))
        congestion_by_hour = [
            20 + 30 * np.sin(h / 6) + np.random.randint(-5, 5) for h in hours
        ]
        congestion_by_hour = np.clip(congestion_by_hour, 0, 100)
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=hours,
            y=congestion_by_hour,
            marker_color=congestion_by_hour,
            marker_colorscale='Reds',
            name='Congestion %'
        ))
        
        fig.update_layout(
            template='plotly_dark',
            height=400,
            xaxis_title='Hour of Day',
            yaxis_title='Congestion Level (%)',
            showlegend=False
        )
        
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.subheader("📊 Traffic Volume by Day")
        
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        volumes = [3200, 3400, 3100, 3500, 3800, 2800, 2400]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=days,
            y=volumes,
            mode='lines+markers',
            name='Traffic Volume',
            line=dict(color='#667eea', width=3),
            fill='tozeroy',
            fillcolor='rgba(102, 126, 234, 0.2)',
            marker=dict(size=10)
        ))
        
        fig.update_layout(
            template='plotly_dark',
            height=400,
            xaxis_title='Day of Week',
            yaxis_title='Vehicles/hour',
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, width='stretch')
    
    st.markdown("---")
    
    # Feature importance
    st.subheader("🎯 Feature Importance (Model Insights)")
    
    features = [
        'Event Attendance',
        'Congestion Level',
        'Time of Day',
        'Weather Condition',
        'Location/Road Segment',
        'Day of Week',
        'Previous Traffic Volume',
        'Construction Activity'
    ]
    
    importance = [0.28, 0.25, 0.18, 0.12, 0.07, 0.05, 0.03, 0.02]
    
    fig = go.Figure(data=[
        go.Bar(
            y=features,
            x=importance,
            orientation='h',
            marker_color=importance,
            marker_colorscale='Viridis'
        )
    ])
    
    fig.update_layout(
        template='plotly_dark',
        height=400,
        xaxis_title='Importance Score',
        showlegend=False
    )
    
    st.plotly_chart(fig, width='stretch')
    
    st.markdown("---")
    
    # Prediction accuracy
    st.subheader("📊 Model Prediction Accuracy")
    
    col1, col2 = st.columns(2)
    
    with col1:
        metrics_data = {
            'Metric': ['Congestion Level', 'Traffic Volume', 'Average Speed', 'Risk Classification'],
            'Accuracy': [87.5, 82.3, 79.1, 91.2]
        }
        
        metrics_df = pd.DataFrame(metrics_data)
        
        fig = px.bar(
            metrics_df,
            x='Accuracy',
            y='Metric',
            orientation='h',
            color='Accuracy',
            color_continuous_scale='Greens'
        )
        
        fig.update_layout(template='plotly_dark', height=300)
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.markdown("#### Accuracy Metrics Explanation")
        st.write(
            """
            - **Congestion Level**: 87.5% - Model accurately predicts congestion percentages
            - **Traffic Volume**: 82.3% - Good prediction of total vehicle count
            - **Average Speed**: 79.1% - Reasonable speed forecasting
            - **Risk Classification**: 91.2% - Excellent risk level categorization
            
            **Overall Model Performance**: 85% average accuracy across all metrics
            """
        )
    
    st.markdown("---")
    
    # Trend analysis
    st.subheader("📈 Traffic Growth Trends")
    
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    traffic_growth = [100, 102, 105, 108, 112, 115, 118, 120, 122, 125, 128, 132]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=months,
        y=traffic_growth,
        mode='lines+markers',
        name='Traffic Index',
        line=dict(color='#f093fb', width=3),
        fill='tozeroy',
        fillcolor='rgba(240, 147, 251, 0.2)',
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        template='plotly_dark',
        height=400,
        yaxis_title='Traffic Index (Baseline=100)',
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, width='stretch')
    
    st.info(
        "**Trend Analysis**: Traffic volume showing 5.2% month-over-month growth, "
        "with seasonal peaks expected in summer months. Consider infrastructure "
        "improvements for peak periods."
    )
# Call render function
render_analytics()

