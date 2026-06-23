"""Map utility functions for Bangalore location mapping"""

import folium
from folium import plugins
import streamlit as st
from folium.plugins import HeatMap, MiniMap
import numpy as _np


def create_bangalore_india_map():
    """
    Create an interactive Folium map of India focused on Bangalore
    Returns a map object that can be displayed in Streamlit
    """
    
    # Bangalore coordinates
    bangalore_lat = 12.9716
    bangalore_lon = 77.5946
    
    # Create base map centered on Bangalore with India visible
    m = folium.Map(
        location=[bangalore_lat, bangalore_lon],
        zoom_start=5,  # Zoom level to show India with Bangalore focus
        tiles='OpenStreetMap'
    )
    
    # Add Bangalore marker with custom styling
    folium.Marker(
        location=[bangalore_lat, bangalore_lon],
        popup='<b>Bangalore</b><br>City of Gardens',
        tooltip='Bangalore',
        icon=folium.Icon(color='red', icon='info-sign', prefix='glyphicon'),
    ).add_to(m)
    
    # Add circle representing traffic event zone (10km radius around Bangalore)
    folium.Circle(
        location=[bangalore_lat, bangalore_lon],
        radius=10000,  # 10km in meters
        color='orange',
        fill=True,
        fillColor='orange',
        fillOpacity=0.2,
        weight=2,
        popup='10km Event Zone',
        tooltip='Potential Traffic Impact Zone'
    ).add_to(m)
    
    # Add some major cities in India as reference points
    major_cities = [
        {'name': 'Delhi', 'lat': 28.7041, 'lon': 77.1025, 'color': 'blue'},
        {'name': 'Mumbai', 'lat': 19.0760, 'lon': 72.8777, 'color': 'blue'},
        {'name': 'Chennai', 'lat': 13.0827, 'lon': 80.2707, 'color': 'blue'},
        {'name': 'Hyderabad', 'lat': 17.3850, 'lon': 78.4867, 'color': 'blue'},
        {'name': 'Kolkata', 'lat': 22.5726, 'lon': 88.3639, 'color': 'blue'},
    ]
    
    for city in major_cities:
        folium.Marker(
            location=[city['lat'], city['lon']],
            popup=f"<b>{city['name']}</b>",
            tooltip=city['name'],
            icon=folium.Icon(color=city['color'], icon='info-sign', prefix='glyphicon'),
        ).add_to(m)
    
    # Add Bangalore zone overlays if forecast exists
    if st.session_state.get('current_forecast'):
        forecast = st.session_state.get('current_forecast')
        
        # Create concentric circles for congestion zones
        if hasattr(forecast, 'predicted_congestion_level'):
            congestion = forecast.predicted_congestion_level
            
            # Determine color based on congestion level
            if congestion > 70:
                color = '#d32f2f'  # Red
                label = 'CRITICAL'
            elif congestion > 50:
                color = '#f57c00'  # Orange
                label = 'HIGH'
            else:
                color = '#388e3c'  # Green
                label = 'MODERATE'
            
            # Add main congestion zone (5km)
            folium.Circle(
                location=[bangalore_lat, bangalore_lon],
                radius=5000,
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.3,
                weight=3,
                popup=f'<b>Congestion Zone</b><br>Level: {congestion:.0f}%<br>Status: {label}',
                tooltip=f'Congestion: {congestion:.0f}%'
            ).add_to(m)
            
            # Add secondary zone (7.5km)
            folium.Circle(
                location=[bangalore_lat, bangalore_lon],
                radius=7500,
                color=color,
                fill=False,
                weight=2,
                opacity=0.5,
                popup='Secondary Impact Zone'
            ).add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    return m


def create_bangalore_detailed_map():
    """
    Create a detailed street-level map of Bangalore with zones
    """
    
    bangalore_lat = 12.9716
    bangalore_lon = 77.5946
    
    m = folium.Map(
        location=[bangalore_lat, bangalore_lon],
        zoom_start=12,  # Zoomed in to see Bangalore streets
        tiles='OpenStreetMap'
    )
    
    # Define traffic zones in Bangalore
    zones = [
        {
            'name': 'MG Road Zone',
            'lat': 12.9698,
            'lon': 77.6010,
            'radius': 800,
            'color': '#e74c3c'
        },
        {
            'name': 'Koramangala Zone',
            'lat': 12.9352,
            'lon': 77.6245,
            'radius': 700,
            'color': '#e67e22'
        },
        {
            'name': 'Whitefield Zone',
            'lat': 12.9698,
            'lon': 77.7499,
            'radius': 1000,
            'color': '#f39c12'
        },
        {
            'name': 'Indiranagar Zone',
            'lat': 12.9716,
            'lon': 77.6412,
            'radius': 800,
            'color': '#3498db'
        },
        {
            'name': 'Malleshwaram Zone',
            'lat': 13.0012,
            'lon': 77.5706,
            'radius': 900,
            'color': '#9b59b6'
        },
    ]
    
    for zone in zones:
        folium.Circle(
            location=[zone['lat'], zone['lon']],
            radius=zone['radius'],
            color=zone['color'],
            fill=True,
            fillColor=zone['color'],
            fillOpacity=0.4,
            weight=2,
            popup=f"<b>{zone['name']}</b>",
            tooltip=zone['name']
        ).add_to(m)
        
        # Add marker at zone center
        folium.Marker(
            location=[zone['lat'], zone['lon']],
            popup=f"<b>{zone['name']}</b><br>Traffic Management Zone",
            tooltip=zone['name'],
            icon=folium.Icon(color='gray', icon='info-sign', prefix='glyphicon'),
        ).add_to(m)
    
    # Add minimap
    minimap = plugins.MiniMap(toggle_display=True)
    m.add_child(minimap)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    return m


def add_congestion_heatmap(m, forecast, num_points: int = 40):
    """Add a congestion heatmap overlay to an existing Folium map based on forecast.

    Args:
        m: folium.Map object
        forecast: TrafficPrediction-like object with predicted_congestion_level and affected_road_segments
        num_points: number of simulated heat points to generate
    """
    try:
        congestion = getattr(forecast, 'predicted_congestion_level', 30)
        intensity = max(0.1, min(1.0, congestion / 100.0))

        bangalore_lat = 12.9716
        bangalore_lon = 77.5946

        heat_data = []
        for i in range(num_points):
            lat = bangalore_lat + (_np.random.rand() - 0.5) * 0.12
            lon = bangalore_lon + (_np.random.rand() - 0.5) * 0.12
            # weight by intensity
            weight = float(intensity * (0.5 + _np.random.rand() * 0.8))
            heat_data.append([lat, lon, weight])

        HeatMap(heat_data, radius=25, blur=20, max_zoom=13).add_to(m)
    except Exception:
        pass


def add_resource_markers(m, forecast, officers:int=None, barricades:int=None):
    """Add synthetic officer and barricade markers around Bangalore for visualization.

    This function places clustered markers around the city center. For production,
    integrate with `generate_zone_deployment` to use real zone coordinates.
    """
    try:
        bangalore_lat = 12.9716
        bangalore_lon = 77.5946

        # derive counts if not provided
        if officers is None:
            officers = max(5, int(getattr(forecast, 'predicted_congestion_level', 30) / 3))
        if barricades is None:
            barricades = max(1, int(officers / 4))

        # place officer markers (blue)
        for i in range(officers):
            lat = bangalore_lat + (_np.random.rand() - 0.5) * 0.08
            lon = bangalore_lon + (_np.random.rand() - 0.5) * 0.08
            folium.CircleMarker(
                location=[lat, lon],
                radius=4,
                color='#1976d2',
                fill=True,
                fill_color='#1976d2',
                fill_opacity=0.9,
                popup='Officer Unit'
            ).add_to(m)

        # place barricade markers (orange)
        for i in range(barricades):
            lat = bangalore_lat + (_np.random.rand() - 0.5) * 0.06
            lon = bangalore_lon + (_np.random.rand() - 0.5) * 0.06
            folium.RegularPolygonMarker(
                location=[lat, lon],
                fill_color='#ff8f00',
                number_of_sides=4,
                radius=6,
                popup='Barricade'
            ).add_to(m)
    except Exception:
        pass


def add_event_markers_to_map(m, event_location=None):
    """
    Add event markers to the map
    
    Args:
        m: Folium map object
        event_location: dict with 'lat' and 'lon' keys
    """
    
    if event_location and 'lat' in event_location and 'lon' in event_location:
        folium.Marker(
            location=[event_location['lat'], event_location['lon']],
            popup='<b>📍 Event Location</b>',
            tooltip='Event Location',
            icon=folium.Icon(color='green', icon='star', prefix='glyphicon'),
        ).add_to(m)
    
    return m
