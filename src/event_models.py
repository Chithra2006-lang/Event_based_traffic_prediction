"""Event and Risk Models for Traffic Intelligence Platform"""

from enum import Enum
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class EventType(str, Enum):
    POLITICAL_RALLY = "Political Rally"
    FESTIVAL = "Festival"
    SPORTS_EVENT = "Sports Event"
    CONSTRUCTION = "Construction Activity"
    EMERGENCY = "Emergency Gathering"
    OTHER = "Other"


class WeatherCondition(str, Enum):
    CLEAR = "Clear"
    RAINY = "Rainy"
    CLOUDY = "Cloudy"
    FOGGY = "Foggy"
    UNKNOWN = "Unknown"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class EventInput(BaseModel):
    event_name: str
    event_type: EventType
    location: str
    date: str
    start_time: str
    end_time: str
    expected_attendance: int
    weather_condition: WeatherCondition = WeatherCondition.UNKNOWN
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class TrafficPrediction(BaseModel):
    predicted_traffic_volume: float
    predicted_average_speed: float
    predicted_congestion_level: float
    congestion_category: str
    risk_level: RiskLevel
    traffic_increase_pct: float
    severity_score: float
    peak_congestion_time: Optional[str] = None
    affected_road_segments: List[str]
    expected_delay_minutes: float


class ResourceRecommendation(BaseModel):
    zone_id: str
    zone_name: str
    officers_required: int
    barricades_required: int
    traffic_control_vehicles: int
    emergency_response_units: int
    signal_adjustment_pct: int
    priority_level: str


class DiversionRoute(BaseModel):
    route_id: str
    route_name: str
    affected_roads: List[str]
    alternative_roads: List[str]
    distance_km: float
    estimated_time_savings_min: float
    congestion_reduction_pct: float


class OperationalPlan(BaseModel):
    event_details: EventInput
    traffic_forecast: TrafficPrediction
    resource_recommendations: List[ResourceRecommendation]
    diversion_routes: List[DiversionRoute]
    emergency_recommendations: List[str]
    generated_at: str


class WhatIfScenario(BaseModel):
    base_attendance: int
    what_if_attendance: int
    old_congestion_level: float
    new_congestion_level: float
    old_traffic_volume: float
    new_traffic_volume: float
    additional_officers_needed: int
    additional_barricades_needed: int
    severity_change: str
