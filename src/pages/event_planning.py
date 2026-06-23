"""Enhanced Event Planning page with integrated forecast - TAB BASED WORKFLOW"""

from session_init import init_session_state
init_session_state()

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent))

from event_models import EventType, WeatherCondition, EventInput, TrafficPrediction, RiskLevel
from data_processing import preprocess_data, create_features, get_feature_columns, load_data
from model_training import load_model, predict_next
from traffic_intelligence import (
    classify_risk_level, generate_zone_deployment, 
    generate_diversion_routes, calculate_expected_delay, get_affected_road_segments
)
from explainability import get_prediction_drivers, generate_recommendations
from smart_alerts import generate_smart_alerts, format_alert_for_display

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / 'models' / 'traffic_model.pkl'
DATA_PATH = PROJECT_ROOT / 'jan to may police violation_anonymized791b166.csv'


@st.cache_data(show_spinner=False)
def load_and_prepare_reference_data(path: str) -> tuple[pd.DataFrame, list[str]]:
    df = load_data(path)
    df = preprocess_data(df)
    df = create_features(df)
    feature_cols = get_feature_columns(df)
    return df, feature_cols


def build_event_feature_df(event_input: EventInput, feature_cols: list[str]) -> pd.DataFrame:
    sample = pd.DataFrame([{
        'timestamp': pd.to_datetime(
            f"{event_input.date} {event_input.start_time}", errors='coerce'
        ),
        'latitude': event_input.latitude or 0.0,
        'longitude': event_input.longitude or 0.0,
        'location': event_input.location or 'unknown',
        'road_segment': event_input.location or 'unknown',
        'event_type': event_input.event_type.value,
        'event_attendance': event_input.expected_attendance,
        'weather_condition': event_input.weather_condition.value,
        'event_flag': 1
    }])

    sample = preprocess_data(sample)
    sample = create_features(sample)

    sample = sample.reindex(columns=feature_cols, fill_value=0)
    return sample


def render_event_planning():
    """Render enhanced event planning with integrated forecast"""
    
    st.markdown("# 📝 Event Planning & Forecast Wizard")
    st.markdown("Create an event, generate forecast, and view resource recommendations")
    
    # Initialize session state for form persistence
    if 'event_form_data' not in st.session_state:
        st.session_state.event_form_data = {
            'name': '',
            'type': 'POLITICAL_RALLY',
            'location': 'Downtown',
            'date': datetime.now() + timedelta(days=7),
            'start_time': datetime.now().time(),
            'end_time': (datetime.combine(datetime.now().date(), datetime.now().time()) + timedelta(hours=4)).time(),
            'attendance': 10000,
            'weather': 'Clear',
            'latitude': 40.7128,
            'longitude': -74.0060
        }
    
    # Create tabs for step-by-step workflow
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Event Details", "🔮 Forecast", "📊 Resources", "🎯 Summary"])
    
    # =============== TAB 1: EVENT DETAILS ===============
    with tab1:
        st.markdown("### Step 1: Enter Event Details")
        st.info("ℹ️ Fill in event information to generate a traffic forecast")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Event Information")
            
            event_name = st.text_input(
                "Event Name",
                value=st.session_state.event_form_data['name'],
                key="event_name_input",
                placeholder="e.g., City Marathon 2024"
            )
            st.session_state.event_form_data['name'] = event_name
            
            event_type_val = st.selectbox(
                "Event Type",
                options=[e.value for e in EventType],
                index=list([e.value for e in EventType]).index(
                    st.session_state.event_form_data['type'] if st.session_state.event_form_data['type'] in [e.value for e in EventType] else 'Political Rally'
                ),
                key="event_type_select"
            )
            st.session_state.event_form_data['type'] = event_type_val
            
            location = st.text_input(
                "Location",
                value=st.session_state.event_form_data['location'],
                key="location_input",
                placeholder="e.g., Downtown, Central Park, Stadium"
            )
            st.session_state.event_form_data['location'] = location
            
            latitude = st.number_input(
                "Latitude",
                value=st.session_state.event_form_data['latitude'],
                format="%.4f",
                key="latitude_input"
            )
            st.session_state.event_form_data['latitude'] = latitude
            
            longitude = st.number_input(
                "Longitude",
                value=st.session_state.event_form_data['longitude'],
                format="%.4f",
                key="longitude_input"
            )
            st.session_state.event_form_data['longitude'] = longitude
        
        with col2:
            st.markdown("#### Date & Time")
            
            event_date = st.date_input(
                "Event Date",
                value=st.session_state.event_form_data['date'],
                key="date_input"
            )
            st.session_state.event_form_data['date'] = event_date
            
            start_time = st.time_input(
                "Start Time",
                value=st.session_state.event_form_data['start_time'],
                key="start_time_input"
            )
            st.session_state.event_form_data['start_time'] = start_time
            
            end_time = st.time_input(
                "End Time",
                value=st.session_state.event_form_data['end_time'],
                key="end_time_input"
            )
            st.session_state.event_form_data['end_time'] = end_time
            
            st.markdown("#### Attendance & Weather")
            
            attendance = st.slider(
                "Expected Attendance",
                min_value=100,
                max_value=200000,
                value=st.session_state.event_form_data['attendance'],
                step=1000,
                key="attendance_slider"
            )
            st.session_state.event_form_data['attendance'] = attendance
            
            weather = st.selectbox(
                "Expected Weather",
                options=[w.value for w in WeatherCondition],
                key="weather_select"
            )
            st.session_state.event_form_data['weather'] = weather
        
        st.markdown("---")
        
        # Generate Forecast Button
        if st.button("✨ Generate Forecast", use_container_width=True, type="primary", key="btn_generate_forecast"):
            if not event_name or not location:
                st.error("⚠️ Please fill in Event Name and Location")
            else:
                with st.spinner("🔄 Analyzing traffic impact..."):
                    try:
                        # Create EventInput object
                        event_input = EventInput(
                            event_name=event_name,
                            event_type=EventType(event_type_val),
                            location=location,
                            date=str(event_date),
                            start_time=str(start_time),
                            end_time=str(end_time),
                            expected_attendance=attendance,
                            weather_condition=WeatherCondition(weather),
                            latitude=latitude,
                            longitude=longitude
                        )
                        
                        model_loaded = False
                        traffic_volume = 0.0
                        avg_speed = 0.0
                        congestion_level = 0.0

                        try:
                            model_data = load_model(str(MODEL_PATH))
                            feature_cols = model_data.get('feature_cols')
                            if feature_cols is None:
                                scaler = model_data.get('scaler')
                                if scaler is not None and hasattr(scaler, 'feature_names_in_'):
                                    feature_cols = list(scaler.feature_names_in_)
                                else:
                                    _, feature_cols = load_and_prepare_reference_data(str(DATA_PATH))

                            model_input = build_event_feature_df(event_input, feature_cols)
                            preds = predict_next(
                                model_data['model'],
                                model_data['scaler'],
                                model_input,
                                feature_cols
                            )[0]

                            traffic_volume = float(preds[0])
                            avg_speed = float(preds[1])
                            congestion_level = float(preds[2])
                            model_loaded = True
                        except Exception as exc:
                            st.warning(
                                f"ML model unavailable, using formula fallback: {exc}"
                            )
                            base_congestion = 30
                            congestion_level = base_congestion + (attendance / 1000) + (int(start_time.hour) in [8,9,17,18]) * 15
                            traffic_volume = 2000 + attendance / 5
                            avg_speed = 45 - (congestion_level / 100) * 20

                        risk_level = classify_risk_level(congestion_level, traffic_volume, attendance)
                        
                        prediction = TrafficPrediction(
                            predicted_traffic_volume=traffic_volume,
                            predicted_average_speed=avg_speed,
                            predicted_congestion_level=congestion_level,
                            congestion_category='HIGH' if congestion_level > 50 else 'MEDIUM' if congestion_level > 30 else 'LOW',
                            risk_level=risk_level,
                            traffic_increase_pct=(congestion_level - 30) / 30 * 100,
                            severity_score=congestion_level,
                            peak_congestion_time=f"{14 if attendance > 50000 else 15}:00",
                            affected_road_segments=['Main Road', 'Central Avenue', 'Highway'],
                            expected_delay_minutes=calculate_expected_delay(congestion_level)
                        )
                        
                        # Store in session
                        st.session_state.current_event = event_input
                        st.session_state.current_forecast = prediction
                        st.session_state.forecast_generated = True
                        
                        st.success("✅ Forecast generated! Check the Forecast tab.")
                        st.balloons()
                    except Exception as e:
                        st.error(f"Error generating forecast: {str(e)}")
    
    # =============== TAB 2: FORECAST ===============
    with tab2:
        st.markdown("### Step 2: Traffic Forecast Analysis")
        
        if not st.session_state.get('forecast_generated', False):
            st.info("👈 Please generate a forecast from Step 1 first")
        else:
            event = st.session_state.current_event
            prediction = st.session_state.current_forecast
            
            # Display forecast metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    label="🚗 Traffic Volume",
                    value=f"{prediction.predicted_traffic_volume:.0f}",
                    delta="vehicles/hour"
                )
            
            with col2:
                st.metric(
                    label="🚦 Avg Speed",
                    value=f"{prediction.predicted_average_speed:.1f}",
                    delta="km/h"
                )
            
            with col3:
                st.metric(
                    label="🔴 Congestion",
                    value=f"{prediction.predicted_congestion_level:.0f}%"
                )
            
            with col4:
                risk_emoji = "🟢" if prediction.risk_level == RiskLevel.LOW else "🟡" if prediction.risk_level == RiskLevel.MEDIUM else "🟠" if prediction.risk_level == RiskLevel.HIGH else "🔴"
                st.metric(
                    label="⚠️ Risk Level",
                    value=f"{risk_emoji} {prediction.risk_level.value}"
                )
            
            st.markdown("---")
            
            # Show prediction drivers
            st.markdown("### 🧠 Why This Forecast?")
            st.markdown("*Understand which factors drive this prediction*")
            
            drivers = get_prediction_drivers(event, prediction)
            
            # Create visualization of drivers
            driver_data = drivers['driver_list']
            driver_names = [name for name, _ in driver_data]
            driver_values = [val for _, val in driver_data]
            
            fig = go.Figure(data=[
                go.Bar(
                    y=driver_names,
                    x=driver_values,
                    orientation='h',
                    marker=dict(
                        color=driver_values,
                        colorscale='Blues',
                        showscale=True
                    ),
                    text=[f'{v:.1f}%' for v in driver_values],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                height=350,
                template='plotly_dark',
                title="Prediction Drivers Breakdown",
                xaxis_title="Contribution %",
                yaxis_title="",
                margin=dict(l=200)
            )
            
            st.plotly_chart(fig, use_container_width=True, key="chart_prediction_drivers")
            
            # Key recommendations
            recommendations = generate_recommendations(prediction, drivers)
            if recommendations:
                st.markdown("### 📋 AI Recommendations")
                for rec in recommendations:
                    st.write(rec)
            
            st.markdown("---")
            
            # Smart alerts
            st.markdown("### 🚨 Smart Alerts & Warnings")
            resources_available = {'available_officers': 100, 'available_barricades': 40}
            alerts = generate_smart_alerts(prediction, resources_available)
            
            if alerts:
                for alert in alerts:
                    st.markdown(format_alert_for_display(alert), unsafe_allow_html=True)
            else:
                st.success("✅ No critical alerts - deployment manageable")

            # ===== Event Impact Side-by-Side Comparison (Before / After) =====
            st.markdown("---")
            st.markdown("### 🔍 Event Impact — Before vs After")

            # baseline assumptions (could be derived from historical module)
            baseline_volume = prediction.predicted_traffic_volume / (1 + prediction.traffic_increase_pct/100)
            baseline_speed = prediction.predicted_average_speed + 5
            baseline_congestion = max(0, prediction.predicted_congestion_level - prediction.traffic_increase_pct)

            col_before, col_spacer, col_after = st.columns([1, 0.1, 1])
            with col_before:
                st.markdown("**BEFORE EVENT**")
                st.metric("Traffic Volume", f"{baseline_volume:.0f}")
                st.metric("Avg Speed", f"{baseline_speed:.1f} km/h")
                st.metric("Congestion", f"{baseline_congestion:.0f}%")

            with col_after:
                st.markdown("**AFTER EVENT**")
                st.metric("Traffic Volume", f"{prediction.predicted_traffic_volume:.0f}", delta=f"+{prediction.traffic_increase_pct:.0f}%")
                st.metric("Avg Speed", f"{prediction.predicted_average_speed:.1f} km/h", delta=f"{prediction.predicted_average_speed - baseline_speed:.1f} km/h")
                st.metric("Congestion", f"{prediction.predicted_congestion_level:.0f}%", delta=f"+{prediction.predicted_congestion_level - baseline_congestion:.0f}%")

            # Visualize impact on the map
            try:
                from map_utils import create_bangalore_detailed_map, add_congestion_heatmap, add_resource_markers
                m_impact = create_bangalore_detailed_map()
                add_congestion_heatmap(m_impact, prediction, num_points=80)
                add_resource_markers(m_impact, prediction)
                st.markdown("**Map Visualization of Impact**")
                import streamlit_folium as stf
                stf.folium_static(m_impact, width=1000, height=450)
            except Exception:
                pass
    
    # =============== TAB 3: RESOURCES ===============
    with tab3:
        st.markdown("### Step 3: Resource Allocation & Deployment")
        
        if not st.session_state.get('forecast_generated', False):
            st.info("👈 Please generate a forecast first")
        else:
            prediction = st.session_state.current_forecast
            
            # Generate zone deployment
            zones = generate_zone_deployment(
                prediction.predicted_congestion_level,
                prediction.traffic_increase_pct
            )
            
            st.markdown("### 👥 Zone-Wise Deployment Plan")
            
            # Create deployment table
            deployment_data = []
            for zone in zones:
                deployment_data.append({
                    'Zone': zone.zone_name,
                    'Officers': zone.officers_required,
                    'Barricades': zone.barricades_required,
                    'Vehicles': zone.traffic_control_vehicles,
                    'Emergency Units': zone.emergency_response_units,
                    'Priority': zone.priority_level
                })
            
            df_deployment = pd.DataFrame(deployment_data)
            
            # Display table
            st.dataframe(df_deployment, use_container_width=True)
            
            # Deployment summary metrics
            total_officers = df_deployment['Officers'].sum()
            total_barricades = df_deployment['Barricades'].sum()
            total_vehicles = df_deployment['Vehicles'].sum()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Officers Required", total_officers)
            with col2:
                st.metric("Total Barricades Required", total_barricades)
            with col3:
                st.metric("Total Vehicles Required", total_vehicles)
            
            st.markdown("---")
            
            # Deployment visualization
            st.markdown("### 📊 Zone Deployment Visualization")
            
            fig_zones = go.Figure()
            
            for i, zone in enumerate(zones):
                fig_zones.add_trace(go.Bar(
                    y=[zone.zone_name],
                    x=[zone.officers_required],
                    name='Officers',
                    orientation='h',
                    marker=dict(color='#FF6B6B')
                ))
                
                fig_zones.add_trace(go.Bar(
                    y=[zone.zone_name],
                    x=[zone.barricades_required],
                    name='Barricades',
                    orientation='h',
                    marker=dict(color='#4ECDC4')
                ))
                
                fig_zones.add_trace(go.Bar(
                    y=[zone.zone_name],
                    x=[zone.traffic_control_vehicles],
                    name='Vehicles',
                    orientation='h',
                    marker=dict(color='#FFE66D')
                ))
            
            fig_zones.update_layout(
                barmode='group',
                height=400,
                template='plotly_dark',
                title="Zone-wise Resource Distribution"
            )
            
            st.plotly_chart(fig_zones, use_container_width=True)
            
            st.markdown("---")
            
            # Export deployment plan
            if st.button("📥 Download Deployment Plan (CSV)", use_container_width=True, key="btn_download_deployment"):
                csv = df_deployment.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"deployment_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
    
    # =============== TAB 4: SUMMARY ===============
    with tab4:
        st.markdown("### Step 4: Event Summary & Next Actions")
        
        if not st.session_state.get('forecast_generated', False):
            st.info("👈 Please generate a forecast first")
        else:
            event = st.session_state.current_event
            prediction = st.session_state.current_forecast
            
            # Event summary card
            st.markdown("#### Event Information")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Event Name:** {event.event_name}")
                st.write(f"**Event Type:** {event.event_type.value}")
                st.write(f"**Location:** {event.location}")
                st.write(f"**Attendance:** {event.expected_attendance:,}")
            
            with col2:
                st.write(f"**Date:** {event.date}")
                st.write(f"**Time:** {event.start_time} - {event.end_time}")
                st.write(f"**Weather:** {event.weather_condition.value}")
                st.write(f"**Duration:** {event.end_time} hours")
            
            st.markdown("---")
            
            # Forecast summary
            st.markdown("#### Forecast Summary")
            st.write(f"""
            - **Traffic Volume:** {prediction.predicted_traffic_volume:.0f} vehicles/hour
            - **Average Speed:** {prediction.predicted_average_speed:.1f} km/h
            - **Congestion Level:** {prediction.predicted_congestion_level:.0f}%
            - **Expected Delays:** {prediction.expected_delay_minutes:.0f} minutes
            - **Risk Level:** {prediction.risk_level.value}
            - **Peak Time:** {prediction.peak_congestion_time}
            """)
            
            st.markdown("---")
            
            # Next actions
            st.markdown("#### 🎯 Next Actions")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🛣️ View Diversion Routes", use_container_width=True, key="btn_view_routes"):
                    st.session_state.selected_page = "route_diversion"
                    st.switch_page("pages/route_diversion.py")
            
            with col2:
                if st.button("📊 Resource Deployment", use_container_width=True, key="btn_resource_deployment"):
                    st.session_state.selected_page = "resource_allocation"
                    st.switch_page("pages/resource_allocation.py")
            
            with col3:
                if st.button("📋 Generate Report", use_container_width=True, key="btn_gen_report"):
                    st.session_state.selected_page = "reports"
                    st.switch_page("pages/reports.py")
            
            st.markdown("---")
            
            # Download options
            st.markdown("#### 📥 Export Options")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📄 Export as JSON", use_container_width=True, key="btn_export_json"):
                    import json
                    export_data = {
                        'event': event.dict(),
                        'forecast': prediction.dict(),
                        'generated_at': datetime.now().isoformat()
                    }
                    st.download_button(
                        label="Download JSON",
                        data=json.dumps(export_data, indent=2, default=str),
                        file_name=f"event_forecast_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
            
            with col2:
                if st.button("📊 Export as CSV", use_container_width=True, key="btn_export_csv"):
                    csv_data = f"""Event Name,{event.event_name}
Event Type,{event.event_type.value}
Location,{event.location}
Attendance,{event.expected_attendance}
Date,{event.date}
Start Time,{event.start_time}
End Time,{event.end_time}
Weather,{event.weather_condition.value}

Traffic Volume,{prediction.predicted_traffic_volume:.0f}
Average Speed,{prediction.predicted_average_speed:.1f}
Congestion Level,{prediction.predicted_congestion_level:.0f}%
Risk Level,{prediction.risk_level.value}
Expected Delays,{prediction.expected_delay_minutes:.0f} minutes
"""
                    st.download_button(
                        label="Download CSV",
                        data=csv_data,
                        file_name=f"event_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )


render_event_planning()
