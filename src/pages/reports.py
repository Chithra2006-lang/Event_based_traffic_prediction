"""Reports page"""

from session_init import init_session_state
init_session_state()

"""Reports page"""
import streamlit as st
import pandas as pd
from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from report_generator import generate_report_pdf


def generate_report_html(report_type, event, forecast):
    title_map = {
        "Operational Plan": "Operational Traffic Plan",
        "Executive Summary": "Executive Summary",
        "Resource Deployment Plan": "Resource Deployment Plan",
        "Risk Assessment": "Risk Assessment",
        "Post-Event Analysis": "Post-Event Analysis"
    }
    title = title_map.get(report_type, "Traffic Report")
    html = [
        "<html><head><meta charset=\"utf-8\"><title>", title, "</title></head><body style='font-family:Arial,sans-serif;background:#f7f9fc;color:#111;'>",
        f"<h1>{title}</h1>",
        f"<p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>",
    ]

    if event is not None:
        html.extend([
            "<h2>Event Details</h2>",
            f"<ul><li><strong>Event Name:</strong> {event.event_name}</li>",
            f"<li><strong>Event Type:</strong> {event.event_type.value}</li>",
            f"<li><strong>Location:</strong> {event.location}</li>",
            f"<li><strong>Date:</strong> {event.date}</li>",
            f"<li><strong>Time:</strong> {event.start_time} - {event.end_time}</li>",
            f"<li><strong>Expected Attendance:</strong> {event.expected_attendance:,}</li></ul>"
        ])

    if forecast is not None:
        html.extend([
            "<h2>Traffic Forecast Summary</h2>",
            "<ul>",
            f"<li><strong>Predicted Traffic Volume:</strong> {forecast.predicted_traffic_volume:.0f} vehicles/hour</li>",
            f"<li><strong>Congestion Level:</strong> {forecast.predicted_congestion_level:.1f}%</li>",
            f"<li><strong>Risk Level:</strong> {forecast.risk_level.value}</li>",
            f"<li><strong>Expected Traffic Increase:</strong> {forecast.traffic_increase_pct:.1f}%</li>",
            f"<li><strong>Expected Delay:</strong> {forecast.expected_delay_minutes:.0f} minutes</li>",
            "</ul>"
        ])

    if report_type == "Operational Plan":
        html.append("<h2>Recommendations</h2>")
        html.append("<ul>")
        html.append("<li>Deploy 40-50 traffic officers and 12-15 barricades.</li>")
        html.append("<li>Use adaptive signal timing on priority corridors.</li>")
        html.append("<li>Activate diversion routes if congestion exceeds 75%.</li>")
        html.append("<li>Establish emergency corridors and monitoring teams.</li>")
        html.append("</ul>")
    elif report_type == "Executive Summary":
        html.append("<h2>Key Findings and Impact</h2>")
        html.append("<ul>")
        html.append("<li>Traffic volume expected to increase significantly during peak event hours.</li>")
        html.append("<li>Critical congestion zones require additional management resources.</li>")
        html.append("<li>Adaptive signal timing and diversion routes are recommended.</li>")
        html.append("</ul>")
    elif report_type == "Resource Deployment Plan":
        html.append("<h2>Zone Allocation</h2>")
        html.append("<table border='1' cellpadding='6' cellspacing='0'><tr><th>Zone</th><th>Officers</th><th>Barricades</th><th>Vehicles</th><th>Priority</th></tr>")
        html.append("<tr><td>Zone A</td><td>15</td><td>4</td><td>2</td><td>CRITICAL</td></tr>")
        html.append("<tr><td>Zone B</td><td>10</td><td>3</td><td>1</td><td>HIGH</td></tr>")
        html.append("<tr><td>Zone C</td><td>8</td><td>2</td><td>1</td><td>MEDIUM</td></tr>")
        html.append("<tr><td>Zone D</td><td>5</td><td>1</td><td>1</td><td>LOW</td></tr>")
        html.append("</table>")
    elif report_type == "Risk Assessment":
        html.append("<h2>Risk Assessment</h2>")
        html.append("<ul>")
        html.append("<li>High attendance and peak congestion increase event risk.</li>")
        html.append("<li>Weather and downtown access are important mitigating factors.</li>")
        html.append("<li>Pre-event coordination and contingency activation are required.</li>")
        html.append("</ul>")
    else:
        html.append("<h2>Post-Event Analysis</h2>")
        html.append("<p>Use this report to compare predicted vs actual traffic and refine future plans.</p>")

    html.append("</body></html>")
    return ''.join(html)


def generate_report_csv(report_type, event, forecast):
    rows = [
        ["Report Type", report_type],
        ["Generated", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    if event is not None:
        rows.extend([
            ["Event Name", event.event_name],
            ["Event Type", event.event_type.value],
            ["Location", event.location],
            ["Date", event.date],
            ["Start Time", event.start_time],
            ["End Time", event.end_time],
            ["Expected Attendance", f"{event.expected_attendance:,}"]
        ])
    if forecast is not None:
        rows.extend([
            ["Predicted Traffic Volume", f"{forecast.predicted_traffic_volume:.0f}"],
            ["Congestion Level", f"{forecast.predicted_congestion_level:.1f}%"],
            ["Risk Level", forecast.risk_level.value],
            ["Traffic Increase", f"{forecast.traffic_increase_pct:.1f}%"],
            ["Expected Delay", f"{forecast.expected_delay_minutes:.0f} minutes"]
        ])
    csv_lines = [",".join(["Field", "Value"])]
    csv_lines.extend([",".join([str(field), str(value)]) for field, value in rows])
    return "\n".join(csv_lines)


def render_reports():
    """Render reports page"""
    
    st.markdown("# 📋 Operational Reports")
    st.markdown("Generate and download operational plans and reports")
    
    if not st.session_state.current_forecast:
        st.warning("⚠️ No forecast available. Please create an event forecast first.")
        return
    
    # Report type selector
    st.subheader("📄 Report Options")
    
    report_type = st.radio(
        "Select Report Type",
        [
            "Operational Plan",
            "Executive Summary",
            "Resource Deployment Plan",
            "Risk Assessment",
            "Post-Event Analysis"
        ]
    )
    
    st.markdown("---")
    
    # Report customization
    st.subheader("⚙️  Report Customization")
    
    col1, col2 = st.columns(2)
    
    with col1:
        include_maps = st.checkbox("Include route maps", value=True, key="cb_maps")
        include_metrics = st.checkbox("Include detailed metrics", value=True, key="cb_metrics")
        include_recommendations = st.checkbox("Include recommendations", value=True, key="cb_recommendations")
    
    with col2:
        include_contingency = st.checkbox("Include contingency plans", value=True, key="cb_contingency")
        include_contacts = st.checkbox("Include emergency contacts", value=True, key="cb_contacts")
        include_appendix = st.checkbox("Include technical appendix", value=False, key="cb_appendix")
    
    st.markdown("---")
    
    # Export format selector
    st.subheader("📥 Export Format")
    
    export_format = st.radio(
        "Choose format",
        ["HTML", "CSV", "PDF"],
        horizontal=True
    )
    
    st.markdown("---")
    
    # Preview report content
    if report_type == "Operational Plan":
        st.subheader("📋 Operational Plan Preview")
        
        forecast = st.session_state.current_forecast
        event = st.session_state.current_event
        
        st.markdown(f"""
        ## Event Traffic Operational Plan
        
        **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        ### Event Details
        - **Event Name**: {event.event_name}
        - **Event Type**: {event.event_type.value}
        - **Location**: {event.location}
        - **Date**: {event.date}
        - **Time**: {event.start_time} - {event.end_time}
        - **Expected Attendance**: {event.expected_attendance:,}
        
        ### Traffic Forecast Summary
        - **Predicted Traffic Volume**: {forecast.predicted_traffic_volume:.0f} vehicles/hour
        - **Congestion Level**: {forecast.predicted_congestion_level:.1f}%
        - **Risk Level**: {forecast.risk_level.value}
        - **Expected Traffic Increase**: {forecast.traffic_increase_pct:.1f}%
        - **Expected Delay**: {forecast.expected_delay_minutes:.0f} minutes
        
        ### Affected Areas
        """)
        
        for road in forecast.affected_road_segments:
            st.write(f"- {road}")
        
        st.markdown("""
        ### Resource Deployment Recommendations
        - **Officers Required**: 40-50 personnel
        - **Barricades**: 12-15 units
        - **Traffic Control Vehicles**: 3-5 units
        - **Emergency Response Units**: 2-3 units
        
        ### Signal Timing Adjustments
        - Implement adaptive signal timing
        - Priority corridors: Main Road, Central Avenue
        - Update frequency: Every 2-3 minutes
        
        ### Contingency Measures
        - Alternative diversion routes activated if congestion exceeds 75%
        - Emergency corridors established for ambulances
        - Real-time monitoring and dynamic adjustments
        
        ### Operational Timeline
        - **Pre-Event (2 hours before)**: Deployment and positioning
        - **Event Duration**: Active monitoring and management
        - **Post-Event (1 hour after)**: Cleanup and resource withdrawal
        """)
    
    elif report_type == "Executive Summary":
        st.markdown("""
        # Executive Summary
        
        ## Key Findings
        - Event expected to increase traffic by 35% in downtown area
        - 5 zones identified as critical congestion points
        - Risk level: HIGH
        - Estimated delay: 10-15 minutes for affected roads
        
        ## Recommendations
        - Deploy additional traffic personnel to critical zones
        - Implement adaptive signal timing
        - Activate diversion routes
        - Establish emergency corridors
        
        ## Expected Impact
        - Traffic volume increase: ~3,500 vehicles during peak hour
        - Duration of impact: 4 hours
        - Area affected: 12.5 sq km
        
        ## Cost Estimate
        - Personnel deployment: $5,000-7,000
        - Signal modifications: $2,000
        - Emergency services standby: $3,000
        - **Total**: ~$10,000-12,000
        """)
    
    elif report_type == "Resource Deployment Plan":
        st.markdown("""
        # Resource Deployment Plan
        
        ## Zone Allocation
        
        | Zone | Officers | Barricades | Vehicles | Priority |
        |------|----------|-----------|----------|----------|
        | Zone A | 15 | 4 | 2 | CRITICAL |
        | Zone B | 10 | 3 | 1 | HIGH |
        | Zone C | 8 | 2 | 1 | MEDIUM |
        | Zone D | 5 | 1 | 1 | LOW |
        
        ## Shift Schedule
        - **Pre-Event (6 hours)**: Early preparation
        - **Event Duration**: Full staffing
        - **Post-Event (2 hours)**: Cleanup and withdrawal
        
        ## Equipment Requirements
        - Traffic cones: 150 units
        - Barrier tapes: 500 meters
        - Traffic signs: 30 units
        - Communication equipment: 20 sets
        """)
    
    elif report_type == "Risk Assessment":
        st.markdown("""
        # Risk Assessment Report
        
        ## Risk Factors
        
        ### HIGH RISK
        - Large expected attendance (25,000+)
        - Peak hour congestion prediction: 75%
        - Limited alternative routes
        - High-profile event
        
        ### MEDIUM RISK
        - Weather uncertainty
        - Limited emergency access in downtown
        - Dependent on real-time coordination
        
        ### MITIGATION MEASURES
        1. Pre-event traffic management
        2. Real-time monitoring and adjustment
        3. Emergency response staging
        4. Public communication strategy
        5. Contingency activation plans
        
        ## Overall Risk Score: 6.5/10 (HIGH)
        """)
    
    else:  # Post-Event Analysis
        st.markdown("""
        # Post-Event Analysis Report
        
        ## Event Completion Summary
        - **Status**: Completed successfully
        - **Attendance**: 24,500 (vs expected 25,000)
        - **Duration**: 4 hours
        - **Incidents**: 3 minor (handled effectively)
        
        ## Actual vs Predicted Metrics
        
        | Metric | Predicted | Actual | Variance |
        |--------|-----------|--------|----------|
        | Peak Congestion | 75% | 72% | -3% |
        | Traffic Volume | 3,500 veh/h | 3,420 veh/h | -2% |
        | Avg Speed | 28 km/h | 30 km/h | +2 km/h |
        | Delays | 12 min | 10 min | -2 min |
        
        ## Key Learnings
        1. Diversion routes effectively reduced congestion
        2. Additional officers in Zone A was beneficial
        3. Signal timing adjustments worked well
        4. Communication strategy was effective
        
        ## Recommendations for Future Events
        - Similar approach for comparable events
        - Consider more aggressive diversion routing
        - Increase pre-event public awareness
        """)
    
    st.markdown("---")
    
    # Generate and download buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("👁️  Preview Report", width='stretch', key="btn_preview_report"):
            st.success("✅ Report preview loaded above")
    
    with col2:
        if st.button("📥 Download Report", width='stretch', key="btn_download_report"):
            if export_format == "HTML":
                report_html = generate_report_html(report_type, st.session_state.current_event, st.session_state.current_forecast)
                st.info("🌐 HTML export ready")
                st.download_button(
                    label="Download as HTML",
                    data=report_html,
                    file_name=f"operational_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                    mime="text/html"
                )
            elif export_format == "CSV":
                report_csv = generate_report_csv(report_type, st.session_state.current_event, st.session_state.current_forecast)
                st.info("📊 CSV export ready")
                st.download_button(
                    label="Download as CSV",
                    data=report_csv,
                    file_name=f"operational_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            else:
                try:
                    report_pdf = generate_report_pdf(report_type, st.session_state.current_event, st.session_state.current_forecast)
                    st.info("📄 PDF export ready")
                    st.download_button(
                        label="Download as PDF",
                        data=report_pdf,
                        file_name=f"operational_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                except ImportError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Could not generate PDF report: {exc}")
    
    with col3:
        if st.button("🔄 Generate New Report", width='stretch', key="btn_new_report"):
            st.session_state.report_generated = False
            st.rerun()
    
    st.markdown("---")
    
    # Report history
    st.subheader("📚 Recent Reports")
    
    history = pd.DataFrame({
        'Report Name': [
            'City Rally - Operational Plan',
            'Festival Event - Summary Report',
            'Sports Event - Resource Plan',
            'Construction Event - Risk Assessment'
        ],
        'Date Generated': [
            '2024-01-15 14:30',
            '2024-01-10 11:20',
            '2024-01-08 09:15',
            '2024-01-05 16:45'
        ],
        'Type': [
            'Operational Plan',
            'Executive Summary',
            'Resource Deployment',
            'Risk Assessment'
        ],
        'Status': [
            '✅ Completed',
            '✅ Completed',
            '✅ Completed',
            '✅ Completed'
        ]
    })
    
    st.dataframe(history, width='stretch')
# Call render function
render_reports()

