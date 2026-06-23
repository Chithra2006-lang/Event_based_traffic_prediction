"""Traffic Intelligence Engine for Event Planning"""

import numpy as np
from typing import List, Dict, Tuple
from src.event_models import (
    RiskLevel, ResourceRecommendation, DiversionRoute, 
    OperationalPlan, WhatIfScenario, EventInput, TrafficPrediction
)


def classify_risk_level(congestion_level: float, traffic_volume: float, attendance: int) -> RiskLevel:
    """Classify risk level based on multiple factors"""
    severity_score = (
        congestion_level * 0.4 + 
        (traffic_volume / 1000) * 0.3 + 
        (attendance / 100000) * 0.3
    )
    
    if severity_score >= 75:
        return RiskLevel.CRITICAL
    elif severity_score >= 50:
        return RiskLevel.HIGH
    elif severity_score >= 25:
        return RiskLevel.MEDIUM
    else:
        return RiskLevel.LOW


def calculate_city_risk_score(events: List[EventInput], forecasts: List[TrafficPrediction]) -> Dict:
    """Calculate a city-wide traffic risk score (0-100) and quick summary metadata.

    Simple weighted blend:
    - Average congestion: 40%
    - Peak congestion: 30%
    - Resource pressure proxy (based on number of events): 20%
    - Ripple factor (number of affected roads): 10%
    """
    if not forecasts:
        return {
            'score': 20,
            'status': 'NORMAL',
            'color': '#388e3c',
            'affected_zones': 0,
            'critical_roads': 0,
            'deployment_window_minutes': 0
        }

    avg_congestion = float(np.mean([f.predicted_congestion_level for f in forecasts]))
    peak_congestion = float(np.max([f.predicted_congestion_level for f in forecasts]))
    num_events = max(1, len([e for e in events if e is not None]))
    total_affected_roads = len(set([r for f in forecasts for r in getattr(f, 'affected_road_segments', [])]))

    resource_pressure = min(100, num_events * 20)  # crude proxy

    score = (avg_congestion * 0.4) + (peak_congestion * 0.3) + (resource_pressure * 0.2) + (total_affected_roads * 0.1)
    score = max(0, min(100, score))

    if score >= 80:
        status = 'CRITICAL'
        color = '#d32f2f'
    elif score >= 60:
        status = 'HIGH'
        color = '#f57c00'
    elif score >= 40:
        status = 'MEDIUM'
        color = '#fbc02d'
    else:
        status = 'NORMAL'
        color = '#388e3c'

    return {
        'score': int(round(score)),
        'status': status,
        'color': color,
        'affected_zones': total_affected_roads,
        'critical_roads': sum(1 for f in forecasts if f.predicted_congestion_level > 70),
        'deployment_window_minutes': 120
    }


def generate_zone_deployment(
    congestion_level: float,
    traffic_increase: float,
    affected_zones: List[str] = None
) -> List[ResourceRecommendation]:
    """Generate zone-wise deployment recommendations"""
    
    if affected_zones is None:
        affected_zones = [f"Zone {chr(65 + i)}" for i in range(min(4, int(congestion_level / 25) + 1))]
    
    recommendations = []
    base_officers = 5
    base_barricades = 2
    
    for i, zone in enumerate(affected_zones):
        intensity_multiplier = 1 + (congestion_level / 100) * (i + 1)
        
        recommendation = ResourceRecommendation(
            zone_id=f"zone_{i}",
            zone_name=zone,
            officers_required=max(5, int(base_officers * intensity_multiplier)),
            barricades_required=max(2, int(base_barricades * intensity_multiplier)),
            traffic_control_vehicles=max(1, int(intensity_multiplier * 2)),
            emergency_response_units=max(1, int(intensity_multiplier)),
            signal_adjustment_pct=min(40, int(congestion_level / 2.5)),
            priority_level="CRITICAL" if congestion_level >= 70 else "HIGH" if congestion_level >= 50 else "MEDIUM"
        )
        recommendations.append(recommendation)
    
    return recommendations


def generate_diversion_routes(
    affected_roads: List[str],
    congestion_level: float,
    traffic_volume: float
) -> List[DiversionRoute]:
    """Generate alternative diversion routes"""
    
    routes = []
    alternative_mapping = {
        "Main Road": ["Ring Road", "Bypass Road"],
        "Central Avenue": ["East-West Connector", "North Road"],
        "Highway": ["Alternate Highway", "Local Roads"],
    }
    
    for i, affected_road in enumerate(affected_roads[:3]):  # Limit to top 3
        alternatives = alternative_mapping.get(affected_road, [f"Alternative {j+1}" for j in range(2)])
        
        savings = min(20, int(congestion_level / 5))
        
        route = DiversionRoute(
            route_id=f"diversion_{i}",
            route_name=f"Route {chr(65 + i)}",
            affected_roads=[affected_road],
            alternative_roads=alternatives,
            distance_km=round(12.5 + np.random.rand() * 5, 1),
            estimated_time_savings_min=savings,
            congestion_reduction_pct=min(40, int(savings * 2))
        )
        routes.append(route)
    
    return routes if routes else [
        DiversionRoute(
            route_id="diversion_0",
            route_name="Route A",
            affected_roads=["Main Road"],
            alternative_roads=["Ring Road", "Bypass Road"],
            distance_km=15.2,
            estimated_time_savings_min=10,
            congestion_reduction_pct=25
        )
    ]


def generate_emergency_recommendations(
    risk_level: RiskLevel,
    congestion_level: float,
    traffic_increase: float,
    attendance: int
) -> List[str]:
    """Generate emergency and operational recommendations"""
    
    recommendations = []
    
    if risk_level == RiskLevel.CRITICAL:
        recommendations.extend([
            "⚠️  CRITICAL: Activate emergency traffic management protocol",
            "🚨 Deploy all available traffic management resources immediately",
            "📞 Notify emergency services and police headquarters",
            "🚔 Position emergency response units at key intersections",
            "📡 Enable real-time traffic monitoring and live updates",
        ])
    elif risk_level == RiskLevel.HIGH:
        recommendations.extend([
            "🔴 HIGH RISK: Increase resource deployment by 30%",
            "🚔 Position additional traffic police at congestion zones",
            "📡 Set up live traffic monitoring network",
        ])
    else:
        recommendations.extend([
            "✓ Moderate risk level detected",
            "📋 Deploy standard traffic management protocol",
        ])
    
    if attendance > 50000:
        recommendations.append("👥 Large attendance expected - Position marshals at entry/exit points")
    
    if congestion_level > 70:
        recommendations.append("🚦 Implement adaptive signal timing every 2-3 minutes")
    
    if traffic_increase > 40:
        recommendations.append("🛣️  Major traffic surge expected - Activate all diversion routes")
    
    return recommendations


def calculate_peak_congestion_time(
    event_start_hour: int,
    event_duration_hours: int
) -> str:
    """Estimate peak congestion time during event"""
    
    peak_offset = max(0, min(event_duration_hours / 2, 2))
    peak_hour = event_start_hour + int(peak_offset)
    
    return f"{peak_hour:02d}:00 - {peak_hour + 1:02d}:00"


def calculate_expected_delay(
    congestion_level: float,
    baseline_travel_time_min: float = 30
) -> float:
    """Estimate expected delay in minutes"""
    
    delay_factor = (congestion_level / 100) * 2
    expected_delay = baseline_travel_time_min * delay_factor
    
    return round(expected_delay, 1)


def generate_what_if_scenario(
    base_attendance: int,
    what_if_attendance: int,
    traffic_forecast: TrafficPrediction
) -> WhatIfScenario:
    """Generate What-If scenario analysis"""
    
    attendance_multiplier = what_if_attendance / base_attendance
    
    new_congestion = min(100, traffic_forecast.predicted_congestion_level * attendance_multiplier)
    new_traffic_volume = traffic_forecast.predicted_traffic_volume * attendance_multiplier
    
    congestion_delta = new_congestion - traffic_forecast.predicted_congestion_level
    
    if congestion_delta > 20:
        severity_change = "SEVERE INCREASE"
    elif congestion_delta > 10:
        severity_change = "MODERATE INCREASE"
    elif congestion_delta > 0:
        severity_change = "SLIGHT INCREASE"
    else:
        severity_change = "IMPROVEMENT"
    
    additional_officers = max(0, int((what_if_attendance - base_attendance) / 5000))
    additional_barricades = max(0, int((what_if_attendance - base_attendance) / 10000))
    
    return WhatIfScenario(
        base_attendance=base_attendance,
        what_if_attendance=what_if_attendance,
        old_congestion_level=round(traffic_forecast.predicted_congestion_level, 2),
        new_congestion_level=round(new_congestion, 2),
        old_traffic_volume=round(traffic_forecast.predicted_traffic_volume, 2),
        new_traffic_volume=round(new_traffic_volume, 2),
        additional_officers_needed=additional_officers,
        additional_barricades_needed=additional_barricades,
        severity_change=severity_change
    )


def get_affected_road_segments(
    location: str,
    congestion_level: float
) -> List[str]:
    """Get affected road segments based on location and congestion"""
    
    location_roads = {
        "downtown": ["Main Road", "Central Avenue", "Market Street"],
        "airport": ["Airport Road", "Expressway", "Highway"],
        "stadium": ["Stadium Avenue", "South Road", "East-West Connector"],
        "mall": ["Mall Road", "Commercial Street", "Ring Road"],
        "park": ["Park Lane", "Green Avenue", "North Road"],
    }
    
    location_key = location.lower().split()[0]
    roads = location_roads.get(location_key, ["Main Road", "Central Avenue", "Ring Road"])
    
    # Return top roads based on congestion
    num_roads = min(3, max(1, int(congestion_level / 25)))
    return roads[:num_roads]
