"""PDF Report Generation for Event Traffic Operations"""

from datetime import datetime
from typing import List, Dict, Any
import io


def generate_operational_report(
    event_name: str,
    event_type: str,
    location: str,
    date: str,
    time_range: str,
    attendance: int,
    congestion_prediction: float,
    traffic_increase: float,
    risk_level: str,
    affected_roads: List[str],
    zones_deployment: List[Dict[str, Any]],
    diversion_routes: List[Dict[str, Any]],
    recommendations: List[str]
) -> str:
    """Generate operational report as HTML (can be converted to PDF)"""
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <title>Event Traffic Operational Plan - {event_name}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
                color: #333;
            }}
            .header {{
                background-color: #1a1a2e;
                color: white;
                padding: 20px;
                text-align: center;
                border-radius: 5px;
                margin-bottom: 20px;
            }}
            .header h1 {{
                margin: 0;
                font-size: 28px;
            }}
            .timestamp {{
                font-size: 12px;
                color: #ccc;
            }}
            .section {{
                background-color: white;
                padding: 15px;
                margin: 10px 0;
                border-left: 4px solid #0066cc;
                border-radius: 3px;
            }}
            .section h2 {{
                color: #0066cc;
                margin-top: 0;
                font-size: 18px;
            }}
            .event-details {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
            }}
            .detail-item {{
                padding: 10px;
                background-color: #f9f9f9;
                border-radius: 3px;
            }}
            .detail-label {{
                font-weight: bold;
                color: #0066cc;
            }}
            .risk-critical {{
                color: #d32f2f;
                font-weight: bold;
            }}
            .risk-high {{
                color: #f57c00;
                font-weight: bold;
            }}
            .risk-medium {{
                color: #fbc02d;
                font-weight: bold;
            }}
            .risk-low {{
                color: #388e3c;
                font-weight: bold;
            }}
            .forecast {{
                display: grid;
                grid-template-columns: 1fr 1fr 1fr;
                gap: 10px;
            }}
            .forecast-card {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px;
                border-radius: 5px;
                text-align: center;
            }}
            .forecast-value {{
                font-size: 24px;
                font-weight: bold;
                margin: 10px 0;
            }}
            .forecast-label {{
                font-size: 12px;
                opacity: 0.9;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
            }}
            th {{
                background-color: #0066cc;
                color: white;
                padding: 10px;
                text-align: left;
            }}
            td {{
                padding: 10px;
                border-bottom: 1px solid #ddd;
            }}
            tr:nth-child(even) {{
                background-color: #f9f9f9;
            }}
            .recommendations {{
                list-style-type: none;
                padding-left: 0;
            }}
            .recommendations li {{
                padding: 8px;
                margin: 5px 0;
                background-color: #f0f4ff;
                border-left: 3px solid #0066cc;
                border-radius: 3px;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                font-size: 12px;
                color: #666;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>EVENT TRAFFIC OPERATIONAL PLAN</h1>
            <p>{event_name}</p>
            <p class="timestamp">Generated: {timestamp}</p>
        </div>
        
        <div class="section">
            <h2>EVENT DETAILS</h2>
            <div class="event-details">
                <div class="detail-item">
                    <span class="detail-label">Event Name:</span> {event_name}
                </div>
                <div class="detail-item">
                    <span class="detail-label">Event Type:</span> {event_type}
                </div>
                <div class="detail-item">
                    <span class="detail-label">Location:</span> {location}
                </div>
                <div class="detail-item">
                    <span class="detail-label">Date:</span> {date}
                </div>
                <div class="detail-item">
                    <span class="detail-label">Time:</span> {time_range}
                </div>
                <div class="detail-item">
                    <span class="detail-label">Expected Attendance:</span> {attendance:,}
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>TRAFFIC FORECAST SUMMARY</h2>
            <div class="forecast">
                <div class="forecast-card">
                    <div class="forecast-label">Congestion Level</div>
                    <div class="forecast-value">{congestion_prediction:.1f}/100</div>
                </div>
                <div class="forecast-card">
                    <div class="forecast-label">Traffic Increase</div>
                    <div class="forecast-value">{traffic_increase:.1f}%</div>
                </div>
                <div class="forecast-card">
                    <div class="forecast-label risk-{risk_level.lower()}">Risk Level</div>
                    <div class="forecast-value risk-{risk_level.lower()}">{risk_level}</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>AFFECTED ROAD SEGMENTS</h2>
            <ul>
                {''.join([f'<li>{road}</li>' for road in affected_roads])}
            </ul>
        </div>
        
        <div class="section">
            <h2>ZONE-WISE DEPLOYMENT PLAN</h2>
            <table>
                <tr>
                    <th>Zone</th>
                    <th>Officers Required</th>
                    <th>Barricades</th>
                    <th>Vehicles</th>
                    <th>Priority</th>
                </tr>
                {''.join([f"<tr><td>{z.get('zone_name', '')}</td><td>{z.get('officers_required', 0)}</td><td>{z.get('barricades_required', 0)}</td><td>{z.get('traffic_control_vehicles', 0)}</td><td>{z.get('priority_level', '')}</td></tr>" for z in zones_deployment])}
            </table>
        </div>
        
        <div class="section">
            <h2>RECOMMENDED DIVERSION ROUTES</h2>
            <table>
                <tr>
                    <th>Route</th>
                    <th>Affected Roads</th>
                    <th>Alternatives</th>
                    <th>Distance (km)</th>
                    <th>Time Savings (min)</th>
                </tr>
                {''.join([f"<tr><td>{r.get('route_name', '')}</td><td>{', '.join(r.get('affected_roads', []))}</td><td>{', '.join(r.get('alternative_roads', []))}</td><td>{r.get('distance_km', 0)}</td><td>{r.get('estimated_time_savings_min', 0)}</td></tr>" for r in diversion_routes])}
            </table>
        </div>
        
        <div class="section">
            <h2>EMERGENCY RECOMMENDATIONS</h2>
            <ul class="recommendations">
                {''.join([f'<li>{rec}</li>' for rec in recommendations])}
            </ul>
        </div>
        
        <div class="footer">
            <p>This is an AI-generated operational plan. Final decisions should be reviewed by traffic management authorities.</p>
            <p>Report ID: {datetime.now().strftime('%Y%m%d%H%M%S')}</p>
        </div>
    </body>
    </html>
    """
    
    return html


def html_to_simple_text(html_content: str) -> str:
    """Convert HTML report to plain text format"""
    import re
    
    text = html_content
    # Remove HTML tags
    text = re.sub('<[^<]+?>', '', text)
    # Decode HTML entities
    text = text.replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    # Clean up whitespace
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    return text


def generate_report_pdf(
    report_type: str,
    event: Any,
    forecast: Any
) -> bytes:
    """Generate operational report as PDF bytes"""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib import colors
    except ImportError as exc:
        raise ImportError(
            'reportlab is required for PDF export. Install it with `pip install reportlab`.'
        ) from exc

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    heading = styles['Heading1']
    subheading = styles['Heading2']
    smaller = ParagraphStyle('smaller', parent=normal, fontSize=9, leading=12)

    story = []
    story.append(Paragraph(f'{report_type}', heading))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', smaller))
    story.append(Spacer(1, 12))

    if event is not None:
        story.append(Paragraph('Event Details', subheading))
        story.append(Spacer(1, 6))
        details_data = [
            ['Event Name', event.event_name],
            ['Event Type', getattr(event.event_type, 'value', event.event_type)],
            ['Location', event.location],
            ['Date', event.date],
            ['Time', f'{event.start_time} - {event.end_time}'],
            ['Expected Attendance', f'{event.expected_attendance:,}']
        ]
        details_table = Table(details_data, colWidths=[140, 320], hAlign='LEFT')
        details_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4)
        ]))
        story.append(details_table)
        story.append(Spacer(1, 12))

    if forecast is not None:
        story.append(Paragraph('Traffic Forecast Summary', subheading))
        story.append(Spacer(1, 6))
        forecast_items = [
            ['Predicted Traffic Volume', f'{forecast.predicted_traffic_volume:.0f} vehicles/hour'],
            ['Congestion Level', f'{forecast.predicted_congestion_level:.1f}%'],
            ['Risk Level', getattr(forecast.risk_level, 'value', forecast.risk_level)],
            ['Traffic Increase', f'{forecast.traffic_increase_pct:.1f}%'],
            ['Expected Delay', f'{forecast.expected_delay_minutes:.0f} minutes']
        ]
        forecast_table = Table(forecast_items, colWidths=[180, 280], hAlign='LEFT')
        forecast_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4)
        ]))
        story.append(forecast_table)
        story.append(Spacer(1, 12))

    if report_type == 'Operational Plan':
        story.append(Paragraph('Recommendations', subheading))
        story.append(Spacer(1, 6))
        recommendation_text = (
            '• Deploy 40-50 traffic officers and 12-15 barricades.<br/>'
            '• Use adaptive signal timing on priority corridors.<br/>'
            '• Activate diversion routes if congestion exceeds 75%.<br/>'
            '• Establish emergency corridors and monitoring teams.'
        )
        story.append(Paragraph(recommendation_text, normal))
    elif report_type == 'Executive Summary':
        story.append(Paragraph('Key Findings and Impact', subheading))
        story.append(Spacer(1, 6))
        summary_text = (
            '• Traffic volume expected to increase significantly during peak event hours.<br/>'
            '• Critical congestion zones require additional management resources.<br/>'
            '• Adaptive signal timing and diversion routes are recommended.'
        )
        story.append(Paragraph(summary_text, normal))
    elif report_type == 'Resource Deployment Plan':
        story.append(Paragraph('Zone Allocation', subheading))
        story.append(Spacer(1, 6))
        zone_data = [
            ['Zone', 'Officers', 'Barricades', 'Vehicles', 'Priority'],
            ['Zone A', '15', '4', '2', 'CRITICAL'],
            ['Zone B', '10', '3', '1', 'HIGH'],
            ['Zone C', '8', '2', '1', 'MEDIUM'],
            ['Zone D', '5', '1', '1', 'LOW']
        ]
        zone_table = Table(zone_data, colWidths=[90, 70, 70, 70, 110], hAlign='LEFT')
        zone_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4)
        ]))
        story.append(zone_table)
    elif report_type == 'Risk Assessment':
        story.append(Paragraph('Risk Assessment', subheading))
        story.append(Spacer(1, 6))
        risk_text = (
            '• High attendance and peak congestion increase event risk.<br/>'
            '• Weather and downtown access are important mitigating factors.<br/>'
            '• Pre-event coordination and contingency activation are required.'
        )
        story.append(Paragraph(risk_text, normal))
    else:
        story.append(Paragraph('Post-Event Analysis', subheading))
        story.append(Spacer(1, 6))
        story.append(Paragraph(
            'Use this report to compare predicted vs actual traffic and refine future plans.', normal
        ))

    story.append(Spacer(1, 18))
    story.append(Paragraph(
        'This is an AI-generated operational plan. Final decisions should be reviewed by traffic management authorities.',
        smaller
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(f'Report ID: {datetime.now().strftime("%Y%m%d%H%M%S")}', smaller))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
