"""Smart alert engine for predictive warnings"""

from typing import List, Dict, Optional
from event_models import TrafficPrediction, RiskLevel


class SmartAlert:
    def __init__(
        self, 
        severity: str, 
        title: str, 
        message: str, 
        recommendations: List[str],
        alert_id: Optional[str] = None
    ):
        self.severity = severity  # CRITICAL, HIGH, MEDIUM, LOW
        self.title = title
        self.message = message
        self.recommendations = recommendations
        self.alert_id = alert_id or f"alert_{hash(title)}"

    def to_dict(self):
        return {
            'id': self.alert_id,
            'severity': self.severity,
            'title': self.title,
            'message': self.message,
            'recommendations': self.recommendations
        }


def generate_smart_alerts(
    prediction: TrafficPrediction,
    resources_available: Dict = None,
    historical_baseline: float = 30
) -> List[SmartAlert]:
    """
    Generate contextual smart alerts before problems occur
    """
    if resources_available is None:
        resources_available = {
            'available_officers': 100,
            'available_barricades': 40,
            'available_vehicles': 15
        }
    
    alerts = []
    
    # Alert 1: Critical High Congestion
    if prediction.predicted_congestion_level > 70:
        alerts.append(SmartAlert(
            severity='CRITICAL',
            title='🚨 CRITICAL CONGESTION EXPECTED',
            message=f'Congestion predicted to reach {prediction.predicted_congestion_level:.0f}% - IMMEDIATE ACTION REQUIRED',
            recommendations=[
                '✓ Increase officer deployment by 25%',
                '✓ Activate ALL 3 diversion routes',
                '✓ Deploy emergency response units',
                '✓ Issue public traffic alerts (1 hour before event start)',
                '✓ Pre-position ambulances at high-risk zones'
            ],
            alert_id='ALERT_CRITICAL_CONGESTION'
        ))
    elif prediction.predicted_congestion_level > 50:
        alerts.append(SmartAlert(
            severity='HIGH',
            title='⚠️ HIGH CONGESTION FORECASTED',
            message=f'Congestion expected at {prediction.predicted_congestion_level:.0f}%',
            recommendations=[
                '✓ Prepare diversion routes for activation',
                '✓ Brief all officers on traffic management',
                '✓ Monitor predictions in real-time for adjustments'
            ],
            alert_id='ALERT_HIGH_CONGESTION'
        ))
    
    # Alert 2: Insufficient Resources
    officers_needed = max(20, int(prediction.severity_score * 1.5))
    if officers_needed > resources_available.get('available_officers', 100):
        alerts.append(SmartAlert(
            severity='HIGH',
            title='👥 INSUFFICIENT OFFICER AVAILABILITY',
            message=f'Need {officers_needed} officers, only {resources_available.get("available_officers", 0)} available',
            recommendations=[
                '✓ Request mutual aid from neighboring zones',
                '✓ Consider event rescheduling to different time',
                '✓ Increase community volunteer coordination',
                '✓ Arrange for off-duty officer call-back'
            ],
            alert_id='ALERT_RESOURCE_SHORTAGE'
        ))
    
    # Alert 3: Peak Hour Overlap
    if prediction.peak_congestion_time:
        try:
            hour = int(prediction.peak_congestion_time.split(':')[0])
            if hour in [8, 9, 17, 18]:
                alerts.append(SmartAlert(
                    severity='HIGH',
                    title='🚗 PEAK HOUR OVERLAP DETECTED',
                    message=f'Event overlaps with rush hour ({prediction.peak_congestion_time}) - compound traffic effect',
                    recommendations=[
                        '✓ Coordinate with public transit for alternate routes',
                        '✓ Increase traffic update frequency to every 15 minutes',
                        '✓ Prepare for 40% higher congestion than baseline',
                        '✓ Deploy extra signage on alternate routes'
                    ],
                    alert_id='ALERT_PEAK_HOUR_OVERLAP'
                ))
        except:
            pass
    
    # Alert 4: High Expected Delays
    if prediction.expected_delay_minutes > 30:
        alerts.append(SmartAlert(
            severity='MEDIUM',
            title='⏱️ SIGNIFICANT DELAYS EXPECTED',
            message=f'Expected delays of {prediction.expected_delay_minutes:.0f} minutes for commuters',
            recommendations=[
                '✓ Issue public alert 2 hours before event',
                '✓ Recommend remote work options for nearby offices',
                '✓ Coordinate with transit agencies',
                f'✓ Recommend alternate routes adding {prediction.expected_delay_minutes * 1.5:.0f} min to travel'
            ],
            alert_id='ALERT_EXPECTED_DELAYS'
        ))
    
    # Alert 5: Multi-zone Impact
    num_zones_affected = min(5, max(1, int(prediction.severity_score / 20)))
    if num_zones_affected > 2:
        alerts.append(SmartAlert(
            severity='MEDIUM',
            title='🗺️ MULTI-ZONE IMPACT',
            message=f'Event will affect {num_zones_affected} zones - widespread coordination needed',
            recommendations=[
                f'✓ Brief officers in all {num_zones_affected} zones',
                '✓ Set up inter-zone communication protocols',
                '✓ Establish zone commanders for each affected area',
                '✓ Schedule pre-event coordination meeting'
            ],
            alert_id='ALERT_MULTI_ZONE'
        ))
    
    # Alert 6: Early Recommendation (Low Congestion - still inform)
    if prediction.predicted_congestion_level <= 30:
        alerts.append(SmartAlert(
            severity='LOW',
            title='✅ LOW CONGESTION FORECASTED',
            message=f'Congestion predicted at only {prediction.predicted_congestion_level:.0f}% - manageable with standard deployment',
            recommendations=[
                '✓ Standard officer deployment sufficient',
                '✓ No diversion routes needed',
                '✓ Pre-event coordination with local businesses'
            ],
            alert_id='ALERT_LOW_CONGESTION'
        ))
    
    return alerts


def format_alert_for_display(alert: SmartAlert) -> str:
    """Format alert for Streamlit display with markdown"""
    
    # Color coding
    if alert.severity == 'CRITICAL':
        emoji = '🔴'
        color_hex = '#d32f2f'
    elif alert.severity == 'HIGH':
        emoji = '🟠'
        color_hex = '#f57c00'
    elif alert.severity == 'MEDIUM':
        emoji = '🟡'
        color_hex = '#fbc02d'
    else:
        emoji = '🟢'
        color_hex = '#388e3c'
    
    html = f"""
    <div style='background-color: {color_hex}; padding: 15px; border-radius: 8px; border-left: 5px solid white; margin-bottom: 15px;'>
        <h3 style='color: white; margin: 0 0 10px 0;'>{emoji} {alert.title}</h3>
        <p style='color: white; margin: 0 0 10px 0; font-size: 0.95em;'>{alert.message}</p>
        <div style='color: white; margin-top: 10px;'>
    """
    
    for rec in alert.recommendations:
        html += f"<p style='margin: 5px 0; font-size: 0.9em;'>{rec}</p>"
    
    html += "</div></div>"
    
    return html


def get_severity_color(severity: str) -> str:
    """Get hex color for severity level"""
    colors = {
        'CRITICAL': '#d32f2f',
        'HIGH': '#f57c00',
        'MEDIUM': '#fbc02d',
        'LOW': '#388e3c'
    }
    return colors.get(severity, '#999999')


def filter_alerts_by_severity(alerts: List[SmartAlert], min_severity: str) -> List[SmartAlert]:
    """Filter alerts to show only those at or above severity level"""
    severity_order = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
    min_index = severity_order.index(min_severity)
    
    return [a for a in alerts if severity_order.index(a.severity) >= min_index]
