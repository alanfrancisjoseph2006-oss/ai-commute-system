"""
Data Simulator - Real-time Traffic, Incident, and Safety Data
Simulates real-world urban conditions based on time of day
"""

from datetime import datetime
import random


class RealTimeDataSimulator:
    """Simulates real-time urban commute data"""
    
    def __init__(self):
        # Define traffic patterns by hour
        self.traffic_patterns = {
            7: {"peak": True, "congestion": 0.85, "period": "morning peak"},
            8: {"peak": True, "congestion": 0.95, "period": "morning peak"},
            9: {"peak": True, "congestion": 0.80, "period": "morning peak"},
            10: {"peak": False, "congestion": 0.40, "period": "late morning"},
            12: {"peak": True, "congestion": 0.75, "period": "lunch"},
            17: {"peak": True, "congestion": 0.90, "period": "evening peak"},
            18: {"peak": True, "congestion": 0.95, "period": "evening peak"},
            19: {"peak": True, "congestion": 0.85, "period": "evening peak"},
            20: {"peak": False, "congestion": 0.45, "period": "evening"},
        }
        
        # Crime hotspots (high-risk areas)
        self.crime_hotspots = {
            "Downtown Core": {"crime_rate": 8.5, "safeness": 40},
            "Industrial District": {"crime_rate": 7.2, "safeness": 45},
            "West Side": {"crime_rate": 6.8, "safeness": 50},
        }
        
        # Safe areas
        self.safe_areas = {
            "Tech Park": {"crime_rate": 1.2, "safeness": 95},
            "Riverside": {"crime_rate": 1.8, "safeness": 92},
            "Oak Ave Corridor": {"crime_rate": 2.1, "safeness": 90},
            "Suburban Zone": {"crime_rate": 0.9, "safeness": 97},
        }
        
        # Common incident types
        self.incident_types = [
            "accident",
            "construction",
            "disabled vehicle",
            "flooding",
            "police activity"
        ]
        
        # Routes in the system (predefined for simulation)
        self.known_routes = {
            "Highway 101": {"contains": ["Highway 101", "Downtown Core"], "distance": 12},
            "Oak Ave → Riverside Dr → Main St": {"contains": ["Oak Ave Corridor", "Riverside"], "distance": 14},
            "Lincoln Blvd": {"contains": ["West Side", "Tech Park"], "distance": 16},
            "Interstate 5": {"contains": ["Industrial District"], "distance": 15},
            "Surface Streets": {"contains": ["Oak Ave Corridor", "Suburban Zone"], "distance": 18},
        }

        # Simulated roadblocks and pedestrian hazards
        self.roadblocks = [
            {"route": "Highway 101", "location": "Downtown Core", "description": "Construction at exit 8", "severity": "major"},
            {"route": "Oak Ave → Riverside Dr → Main St", "location": "Riverside", "description": "Utility work blocking a lane", "severity": "moderate"},
            {"route": "Market Street Pedestrian Path", "location": "Market Street", "description": "Temporary footpath closure, follow alternate walkover bridge", "severity": "medium"},
        ]
    
    def get_current_traffic(self, current_time):
        """Get traffic conditions for current hour"""
        try:
            hour = int(current_time.split(":")[0])
        except:
            hour = 9
        
        # Default moderate traffic if hour not in pattern
        pattern = self.traffic_patterns.get(hour, {
            "peak": False,
            "congestion": 0.50,
            "period": "off-peak"
        })
        
        # Add some randomness
        pattern["congestion"] += random.uniform(-0.1, 0.15)
        pattern["congestion"] = max(0.1, min(0.95, pattern["congestion"]))
        
        return {
            "hour": hour,
            "congestion_level": pattern["congestion"],
            "is_peak_hour": pattern["peak"],
            "period": pattern["period"],
            "traffic_quality": "heavy" if pattern["congestion"] > 0.7 else "moderate" if pattern["congestion"] > 0.4 else "light"
        }
    
    def get_incidents(self, current_time):
        """Generate random incidents on routes"""
        hour = int(current_time.split(":")[0]) if ":" in current_time else 9
        
        # During peak hours, more incidents occur
        incident_probability = 0.7 if hour in [7, 8, 9, 17, 18, 19] else 0.3
        
        incidents = []
        for route_name in list(self.known_routes.keys())[:3]:  # Random incidents on some routes
            if random.random() < incident_probability:
                incident = {
                    "route": route_name,
                    "type": random.choice(self.incident_types),
                    "severity": random.choice(["minor", "moderate", "major"]),
                    "impact_minutes": random.randint(5, 25)
                }
                incidents.append(incident)

        # Add roadblock incidents separately
        for block in self.roadblocks:
            if random.random() < 0.5:
                incidents.append({
                    "route": block["route"],
                    "type": "roadblock",
                    "severity": block["severity"],
                    "impact_minutes": 10 if block["severity"] == "medium" else 20,
                    "description": block["description"]
                })

        return incidents

    def get_roadblocks(self):
        """Return current roadblocks for display"""
        return self.roadblocks

    def get_weather(self, current_time):
        """Simulate weather conditions"""
        # Randomly choose weather (70% clear, 20% rain, 10% snow/hazardous)
        weather_roll = random.random()
        
        if weather_roll < 0.7:
            return {
                "condition": "clear",
                "impact_multiplier": 1.0,
                "road_hazard": False
            }
        elif weather_roll < 0.9:
            return {
                "condition": "rain",
                "impact_multiplier": 1.25,
                "road_hazard": True
            }
        else:
            return {
                "condition": "snow",
                "impact_multiplier": 1.5,
                "road_hazard": True
            }
    
    def get_all_data(self, current_time):
        """Aggregate all real-time data"""
        return {
            "traffic": self.get_current_traffic(current_time),
            "incidents": self.get_incidents(current_time),
            "safety": self.get_safety_data(),
            "weather": self.get_weather(current_time),
            "roadblocks": self.get_roadblocks(),
            "timestamp": datetime.now().isoformat(),
            "routes_in_system": self.known_routes
        }


def get_real_time_data(current_time):
    """Main function to fetch real-time data"""
    simulator = RealTimeDataSimulator()
    return simulator.get_all_data(current_time)
