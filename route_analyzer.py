"""
Route Analyzer - AI Engine for Route Evaluation and Scoring
Multi-factor algorithm balancing safety, efficiency, and reliability
"""

import random


class RouteAnalyzer:
    """Analyzes candidate routes using multi-factor AI scoring"""
    
    def __init__(self, start, destination, current_time):
        self.start = start
        self.destination = destination
        self.current_time = current_time
        
        # Define candidate routes (in real system, use navigation API)
        self.candidate_routes = [
            {
                "name": "Oak Ave → Riverside Dr → Main St",
                "distance": 14,
                "base_time": 20,
                "areas": ["Oak Ave Corridor", "Riverside"],
                "mode": "driving",
                "description": "Main arterial route with moderate traffic and good lighting.",
                "coordinates": [
                    [37.776, -122.417], [37.779, -122.415], [37.782, -122.412], [37.785, -122.409]
                ]
            },
            {
                "name": "Highway 101 Direct",
                "distance": 12,
                "base_time": 16,
                "areas": ["Highway 101", "Downtown Core"],
                "mode": "driving",
                "description": "Fast highway route with high speed but higher incident risk.",
                "coordinates": [
                    [37.776, -122.417], [37.780, -122.420], [37.784, -122.423], [37.788, -122.427]
                ]
            },
            {
                "name": "Lincoln Blvd Scenic",
                "distance": 16,
                "base_time": 23,
                "areas": ["West Side", "Tech Park"],
                "mode": "driving",
                "description": "Longer surface street route through a safer suburban corridor.",
                "coordinates": [
                    [37.776, -122.417], [37.774, -122.414], [37.772, -122.410], [37.770, -122.406]
                ]
            },
            {
                "name": "River Park Footpath via Walkover Bridge",
                "distance": 2.8,
                "base_time": 18,
                "areas": ["Riverside", "River Park"],
                "mode": "walking",
                "description": "Safe pedestrian route using the walkover bridge and dedicated footpath.",
                "coordinates": [
                    [37.776, -122.417], [37.777, -122.416], [37.779, -122.415], [37.781, -122.413]
                ]
            },
            {
                "name": "Market Street Pedestrian Path",
                "distance": 3.2,
                "base_time": 20,
                "areas": ["Downtown Core", "Market Street"],
                "mode": "walking",
                "description": "Foot-friendly route with covered walkways and pedestrian crossings.",
                "coordinates": [
                    [37.776, -122.417], [37.777, -122.419], [37.778, -122.421], [37.780, -122.423]
                ]
            }
        ]
    
    def calculate_congestion_impact(self, route, traffic_data, incidents):
        """Calculate congestion factor for a route"""
        base_congestion = traffic_data["traffic"]["congestion_level"]
        
        # Check for incidents on this route
        incident_impact = 0
        for incident in incidents:
            if incident["route"] in route["name"]:
                multiplier = {"minor": 1.1, "moderate": 1.25, "major": 1.5}
                incident_impact = max(incident_impact, multiplier[incident["severity"]])
        
        # Apply weather impact
        congestion_factor = base_congestion * traffic_data["weather"]["impact_multiplier"]
        if incident_impact > 0:
            congestion_factor = max(congestion_factor, incident_impact)

        # Walking routes are not blocked by vehicle congestion, but may be affected by roadblocks.
        if route["mode"] == "walking":
            congestion_factor = min(congestion_factor, 0.4)
            for block in traffic_data.get("roadblocks", []):
                if block["route"] in route["name"] or block["location"] in route["areas"]:
                    congestion_factor = max(congestion_factor, 0.7)
                    incident_impact = max(incident_impact, 1.3)

        return congestion_factor
    
    def calculate_safety_score(self, route, safety_data):
        """Calculate safety score for a route (0-100)"""
        base_score = 80  # Start with moderate safety
        
        # Check for crime hotspots in route
        hotspots = safety_data["hotspots"]
        safe_areas = safety_data["safe_areas"]
        
        for area in route["areas"]:
            if area in hotspots:
                base_score -= (10 - (hotspots[area]["safeness"] / 10))
            elif area in safe_areas:
                base_score += (safe_areas[area]["safeness"] / 15)
        
        # Constrain to 0-100
        return max(10, min(100, base_score))
    
    def calculate_eta(self, route, congestion_factor, weather_data):
        """Calculate estimated time of arrival"""
        base_time = route["base_time"]
        
        # Apply congestion multiplier
        congestion_time = base_time * congestion_factor
        
        # Add buffer for safety (slightly longer is safer than rushed)
        buffer = 1.05
        
        eta = int(congestion_time * buffer)
        return max(route["base_time"], eta)
    
    def calculate_reliability_score(self, route, incidents, traffic_data):
        """Calculate route reliability (0-100)"""
        base_reliability = 85
        
        # Reduce for incidents
        for incident in incidents:
            if incident["route"] in route["name"]:
                base_reliability -= 20
        
        # Reduce for peak hour unpredictability
        if traffic_data["traffic"]["is_peak_hour"]:
            base_reliability -= 15
        
        # Surface streets more reliable than highways in traffic
        if "Highway" in route["name"]:
            base_reliability -= 10

        if route["mode"] == "walking":
            base_reliability += 10
            for block in traffic_data.get("roadblocks", []):
                if block["location"] in route["areas"] or block["route"] in route["name"]:
                    base_reliability -= 15

        return max(20, min(100, base_reliability))
    
    def analyze_routes(self, real_time_data, commute_mode="driving"):
        """Analyze all candidate routes and return scored data"""
        self.real_time_data = real_time_data
        analyzed_routes = []
        
        for route in self.candidate_routes:
            if commute_mode == "walking" and route["mode"] != "walking":
                continue
            if commute_mode == "driving" and route["mode"] == "walking":
                continue

            # Calculate metrics
            congestion_factor = self.calculate_congestion_impact(
                route, real_time_data, real_time_data["incidents"]
            )
            safety_score = self.calculate_safety_score(route, real_time_data["safety"])
            eta = self.calculate_eta(route, congestion_factor, real_time_data["weather"])
            if route["mode"] == "walking":
                traffic_score = 100
            else:
                traffic_score = max(10, int(100 * (1 - min(congestion_factor, 0.95))))

            # Eco score encourages walking routes and penalizes longer/highway driving routes
            if route["mode"] == "walking":
                eco_score = 95
            else:
                eco_score = int(max(20, min(100, 100 - route["distance"] * 2 - congestion_factor * 20)))
                if "Highway" in route["name"]:
                    eco_score = max(10, eco_score - 10)

            reliability = self.calculate_reliability_score(
                route, real_time_data["incidents"], real_time_data
            )
            
            # Identify safety issues
            safety_issues = []
            for area in route["areas"]:
                if area in real_time_data["safety"]["hotspots"]:
                    safety_issues.append(f"{area} (high crime area)")
            
            # Identify traffic issues
            traffic_issues = []
            for incident in real_time_data["incidents"]:
                if incident["route"] in route["name"]:
                    traffic_issues.append(f"{incident['type']} (+{incident['impact_minutes']}min)")
            
            # Determine congestion level text
            if congestion_factor > 0.8:
                congestion_level = "HEAVY"
            elif congestion_factor > 0.5:
                congestion_level = "MODERATE"
            else:
                congestion_level = "LIGHT"
            
            analyzed_routes.append({
                "name": route["name"],
                "distance": route["distance"],
                "base_time": route["base_time"],
                "congestion_factor": round(congestion_factor, 2),
                "eta": eta,
                "duration": eta,
                "safety_score": int(safety_score),
                "traffic_score": traffic_score,
                "eco_score": eco_score,
                "reliability_score": reliability,
                "safety_issues": safety_issues,
                "traffic_issues": traffic_issues,
                "congestion_level": congestion_level,
                "areas": route["areas"],
                "mode": route["mode"],
                "description": route.get("description", ""),
                "coordinates": route.get("coordinates", [])
            })
        
        return analyzed_routes

    def get_ai_recommendation(self, routes_analysis, real_time_data, user_profile, current_time):
        """Return recommendation payload for a set of analyzed routes"""
        return calculate_recommendation(
            routes_analysis,
            real_time_data,
            current_time,
            user_weights=user_profile.get_personalized_weights() if user_profile else None,
            user_profile=user_profile
        )


def calculate_recommendation(routes_analysis, real_time_data, current_time, 
                            user_weights=None, user_profile=None):
    """AI engine to recommend best route based on multi-factor scoring
    
    Supports personalized weights from user preferences
    """
    
    if not routes_analysis:
        return None
    
    # Use personalized weights if provided, otherwise use defaults
    if user_weights:
        safety_weight = user_weights.get("safety", 0.40)
        traffic_weight = user_weights.get("traffic", 0.35)
        reliability_weight = user_weights.get("reliability", 0.20)
        distance_weight = user_weights.get("distance", 0.05)
    else:
        # Default weights: Safety (40%), Traffic (35%), Reliability (20%), Distance (5%)
        safety_weight = 0.40
        traffic_weight = 0.35
        reliability_weight = 0.20
        distance_weight = 0.05
    
    # Apply user preferences filtering if profile provided
    if user_profile:
        routes_analysis = user_profile.apply_preferences_to_scores(routes_analysis)
    
    best_score = -1
    best_route = None
    scores_breakdown = []
    
    for route in routes_analysis:
        # Normalized scores (0-100)
        safety = route["safety_score"]
        traffic = route["traffic_score"]
        reliability = route["reliability_score"]
        efficiency = 100 - (route["distance"] / 20 * 100)  # Normalize distance
        
        # Apply personalized weights
        composite = (
            safety * safety_weight +
            traffic * traffic_weight +
            reliability * reliability_weight +
            efficiency * distance_weight
        )
        
        # Apply user preference boost if exists
        if "user_preference_boost" in route:
            composite *= route["user_preference_boost"]
        
        scores_breakdown.append({
            "route": route["name"],
            "safety": safety,
            "traffic": traffic,
            "reliability": reliability,
            "efficiency": efficiency,
            "composite": composite
        })
        
        if composite > best_score:
            best_score = composite
            best_route = route
    
    # Generate reasoning
    reasoning = []
    
    # Traffic advantages
    sorted_routes = sorted(routes_analysis, key=lambda r: r["congestion_factor"])
    if len(sorted_routes) > 1 and best_route != sorted_routes[0]:
        compare_route = sorted_routes[0]
        if best_route["congestion_factor"] < compare_route["congestion_factor"]:
            faster_than = compare_route["name"]
            time_saved = compare_route["eta"] - best_route["eta"]
            reasoning.append(f"{time_saved} minutes faster than {faster_than}")
    elif len(sorted_routes) > 1:
        compare_route = sorted_routes[1]
        time_saved = compare_route["eta"] - best_route["eta"]
        reasoning.append(f"{time_saved} minutes faster than {compare_route['name']}")
    
    # Safety advantages
    if best_route["safety_score"] >= max(r["safety_score"] for r in routes_analysis) - 5:
        if any(r["safety_issues"] for r in routes_analysis if r["name"] != best_route["name"]):
            other_issues = [r["safety_issues"] for r in routes_analysis 
                          if r["name"] != best_route["name"] and r["safety_issues"]]
            reasoning.append("Avoids high-crime areas that other routes pass through")
    
    # Weather adaptation
    if real_time_data["weather"]["condition"] != "clear":
        reasoning.append(f"Route optimized for {real_time_data['weather']['condition']} conditions")
    
    # Time-of-day optimization
    if real_time_data["traffic"]["is_peak_hour"]:
        reasoning.append(f"Best choice for {real_time_data['traffic']['period']} congestion")
    
    # Fallback reasoning
    if not reasoning:
        reasoning.append(f"Balanced {best_route['eta']}-min commute with {best_route['safety_score']} safety score")
    
    # Gather alerts from real-time data
    alerts = []
    for incident in real_time_data["incidents"]:
        if any(r["name"] == incident["route"] for r in routes_analysis):
            routes_affected = [r["name"] for r in routes_analysis if incident["route"] in r["name"]]
            if routes_affected:
                alerts.append(f"{incident['type'].title()} on {incident['route']} (+{incident['impact_minutes']} min)")
    
    if real_time_data["weather"]["road_hazard"]:
        alerts.append(f"Road hazard: {real_time_data['weather']['condition'].upper()}")
    
    # Final decision statement
    decision = f"Leave now via {best_route['name']} for optimal safe commute ({best_route['eta']} min ETA)"
    
    # Confidence based on composite score and data certainty
    confidence = int(best_score / 100 * 100)  # Convert to percentage
    confidence = min(99, max(70, confidence))  # Constrain 70-99%
    
    best_route_payload = {
        **best_route,
        "reasoning": reasoning
    }

    return {
        "route": best_route_payload,
        "confidence": confidence,
        "alerts": alerts,
        "decision": decision,
        "all_routes": routes_analysis,
        "scores_breakdown": scores_breakdown
    }
