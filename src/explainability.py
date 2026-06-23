"""Explainability module for AI predictions - explains WHY predictions are made"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from event_models import EventInput, TrafficPrediction


def calculate_attendance_factor(attendance: int, baseline: int = 50000) -> float:
    """Calculate congestion contribution from attendance"""
    return min(45, (attendance / baseline) * 45)  # Attendance contributes max 45%


def calculate_event_type_factor(event_type: str) -> float:
    """Calculate congestion from event type"""
    factors = {
        'Political Rally': 25,
        'Festival': 30,
        'Sports Event': 35,
        'Construction Activity': 20,
        'Emergency Gathering': 40,
        'Other': 15
    }
    return factors.get(event_type, 15)


def calculate_weather_factor(weather: str) -> float:
    """Calculate congestion from weather"""
    factors = {
        'Clear': 5,
        'Cloudy': 10,
        'Rainy': 20,
        'Foggy': 25,
        'Unknown': 10
    }
    return factors.get(weather, 10)


def calculate_weekend_factor(date_str: str) -> float:
    """Calculate congestion from day of week"""
    from datetime import datetime
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
        # Weekend (5=Sat, 6=Sun) has higher impact
        return 15 if date.weekday() >= 5 else 8
    except:
        return 10


def calculate_time_factor(time_str: str) -> float:
    """Calculate congestion from time of day"""
    try:
        hour = int(time_str.split(':')[0])
        # Peak hours: 8-10am, 5-7pm
        if hour in [8, 9, 17, 18]:
            return 15
        elif hour in [7, 10, 16, 19]:
            return 10
        else:
            return 5
    except:
        return 8


def calculate_historical_factor(location: str) -> float:
    """Calculate congestion from historical baseline"""
    # Simulated historical data
    baselines = {
        'Downtown': 20,
        'Central Park': 18,
        'Stadium': 22,
        'Airport': 15,
        'Highway': 25
    }
    return baselines.get(location, 20)


def get_prediction_drivers(
    event: EventInput,
    prediction: TrafficPrediction,
    base_congestion: float = 30
) -> Dict:
    """
    Explain prediction by breaking down contributions
    Returns drivers and their contribution percentages
    """
    
    drivers = {
        'Attendance Impact': calculate_attendance_factor(event.expected_attendance),
        'Event Type Impact': calculate_event_type_factor(event.event_type.value),
        'Weather Impact': calculate_weather_factor(event.weather_condition.value),
        'Time of Day Impact': calculate_time_factor(event.start_time),
        'Weekend/Holiday Impact': calculate_weekend_factor(event.date),
        'Historical Baseline': calculate_historical_factor(event.location),
    }
    
    # Calculate percentages
    total_additional = sum(drivers.values())
    
    result = {
        'drivers': drivers,
        'total_predicted': prediction.predicted_congestion_level,
        'base_congestion': base_congestion,
        'driver_list': sorted(
            [(k, v) for k, v in drivers.items()],
            key=lambda x: x[1],
            reverse=True
        ),
        'top_3_factors': sorted(
            [(k, v) for k, v in drivers.items()],
            key=lambda x: x[1],
            reverse=True
        )[:3]
    }
    
    return result


def generate_recommendations(
    prediction: TrafficPrediction,
    drivers: Dict
) -> List[str]:
    """
    Generate actionable recommendations based on prediction drivers
    """
    recommendations = []
    
    if drivers['top_3_factors']:
        top_factor = drivers['top_3_factors'][0][0]
        
        if 'Attendance' in top_factor:
            recommendations.append("💡 High attendance is the main driver - increase crowd management zones")
        elif 'Event Type' in top_factor:
            recommendations.append(f"💡 Event type creates significant impact - deploy additional personnel")
        elif 'Weather' in top_factor:
            recommendations.append("💡 Weather is a major factor - increase visibility and safety measures")
        elif 'Time' in top_factor:
            recommendations.append("💡 Peak hour timing - deploy maximum resources early")
        elif 'Weekend' in top_factor:
            recommendations.append("💡 Weekend event requires 20% more resources")
    
    if prediction.predicted_congestion_level > 70:
        recommendations.append("🚨 CRITICAL: Consider event rescheduling or attendance cap")
        recommendations.append("🚨 CRITICAL: Activate all alternative routes immediately")
    elif prediction.predicted_congestion_level > 50:
        recommendations.append("⚠️  HIGH: Prepare contingency diversion routes")
        recommendations.append("⚠️  HIGH: Brief all officers on traffic management protocols")
    
    return recommendations


def format_drivers_for_display(drivers: Dict) -> str:
    """Format drivers for Streamlit markdown display"""
    output = "### 🧠 Why This Forecast?\n\n"
    
    output += f"**Total Predicted Congestion:** {drivers['total_predicted']:.1f}%\n"
    output += f"**Base Congestion:** {drivers['base_congestion']:.1f}%\n\n"
    
    output += "**Contributing Factors:**\n"
    for factor, value in drivers['driver_list']:
        pct = (value / sum([v for _, v in drivers['driver_list']])) * 100
        bar_length = int(pct / 5)
        bar = "█" * bar_length
        output += f"- {factor}: {value:.1f}% {bar}\n"
    
    return output
