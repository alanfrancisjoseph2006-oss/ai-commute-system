"""
User Preferences & Personalization System
Stores user preferences, history, and customizations
"""

import json
import os
from datetime import datetime
from pathlib import Path


class UserProfile:
    """Manages individual user preferences and history"""
    
    def __init__(self, user_id="default"):
        self.user_id = user_id
        self.profile_dir = Path(f".user_profiles/{user_id}")
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.preferences_file = self.profile_dir / "preferences.json"
        self.history_file = self.profile_dir / "commute_history.json"
        
        self.preferences = self._load_preferences()
        self.commute_history = self._load_history()
    
    def _load_preferences(self):
        """Load user preferences from file"""
        if self.preferences_file.exists():
            with open(self.preferences_file, 'r') as f:
                return json.load(f)
        
        return {
            "safety_weight": 0.40,          # 40% default
            "traffic_weight": 0.35,         # 35% default
            "reliability_weight": 0.20,     # 20% default
            "distance_weight": 0.05,        # 5% default
            "preferred_routes": [],
            "avoid_areas": [],
            "avoid_route_types": [],        # e.g., "highway"
            "max_commute_time": 60,         # minutes
            "safety_threshold": 70,         # minimum safety score
            "prefer_scenic": False,
            "prefer_transit_friendly": False,
            "carbon_aware": False,
            "notification_enabled": True,
            "favorite_time_range": None,    # e.g., "9:00-9:30"
        }
    
    def _load_history(self):
        """Load commute history from file"""
        if self.history_file.exists():
            with open(self.history_file, 'r') as f:
                return json.load(f)
        return []
    
    def save_preferences(self):
        """Save preferences to file"""
        with open(self.preferences_file, 'w') as f:
            json.dump(self.preferences, f, indent=2)
    
    def set_preference(self, key, value):
        """Update a single preference"""
        self.preferences[key] = value
        self.save_preferences()
    
    def set_weight_preference(self, safety=None, traffic=None, 
                             reliability=None, distance=None):
        """Quick way to set weight preferences"""
        if safety is not None:
            self.preferences["safety_weight"] = safety
        if traffic is not None:
            self.preferences["traffic_weight"] = traffic
        if reliability is not None:
            self.preferences["reliability_weight"] = reliability
        if distance is not None:
            self.preferences["distance_weight"] = distance
        
        # Normalize to sum to 1.0
        total = (self.preferences["safety_weight"] + 
                self.preferences["traffic_weight"] + 
                self.preferences["reliability_weight"] + 
                self.preferences["distance_weight"])
        
        self.preferences["safety_weight"] /= total
        self.preferences["traffic_weight"] /= total
        self.preferences["reliability_weight"] /= total
        self.preferences["distance_weight"] /= total
        
        self.save_preferences()
    
    def log_commute(self, route_name, destination, recommended_route, 
                   route_taken, actual_time, predicted_time, 
                   incidents_encountered=None, safety_rating=None):
        """Log a completed commute"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "route_name": route_name,
            "destination": destination,
            "recommended_route": recommended_route,
            "route_taken": route_taken,
            "actual_time": actual_time,
            "predicted_time": predicted_time,
            "time_diff": actual_time - predicted_time,
            "was_recommendation_correct": route_taken == recommended_route,
            "incidents": incidents_encountered or [],
            "safety_rating": safety_rating,
        }
        self.commute_history.append(entry)
        self._save_history()
        
        # Learn from this commute
        self._learn_from_commute(entry)
    
    def _save_history(self):
        """Save history to file"""
        with open(self.history_file, 'w') as f:
            json.dump(self.commute_history, f, indent=2)
    
    def _learn_from_commute(self, entry):
        """Adjust preferences based on user behavior"""
        # If user took a different route, maybe they prefer it
        if not entry["was_recommendation_correct"]:
            if entry["route_taken"] not in self.preferences["preferred_routes"]:
                self.preferences["preferred_routes"].append(entry["route_taken"])
                self.save_preferences()
        
        # If they rated it unsafe, add to avoid list
        if entry["safety_rating"] and entry["safety_rating"] < 5:
            if entry["route_name"] not in self.preferences["avoid_routes"]:
                self.preferences["avoid_routes"].append(entry["route_name"])
                self.save_preferences()
    
    def get_statistics(self):
        """Get commute statistics"""
        if not self.commute_history:
            return {
                "total_commutes": 0,
                "avg_actual_time": 0,
                "avg_predicted_time": 0,
                "prediction_accuracy": 0,
                "most_used_route": None,
                "fastest_route": None,
                "safest_route": None,
            }
        
        total = len(self.commute_history)
        avg_actual = sum(c["actual_time"] for c in self.commute_history) / total
        avg_predicted = sum(c["predicted_time"] for c in self.commute_history) / total
        
        # Group by route
        routes_data = {}
        for commute in self.commute_history:
            route = commute["route_taken"]
            if route not in routes_data:
                routes_data[route] = {"times": [], "count": 0}
            routes_data[route]["times"].append(commute["actual_time"])
            routes_data[route]["count"] += 1
        
        most_used = max(routes_data.items(), 
                       key=lambda x: x[1]["count"])[0] if routes_data else None
        fastest = min(routes_data.items(), 
                     key=lambda x: sum(x[1]["times"])/len(x[1]["times"]))[0] if routes_data else None
        
        return {
            "total_commutes": total,
            "avg_actual_time": round(avg_actual, 1),
            "avg_predicted_time": round(avg_predicted, 1),
            "prediction_accuracy": round((1 - abs(avg_actual - avg_predicted) / avg_predicted) * 100, 1),
            "most_used_route": most_used,
            "fastest_route": fastest,
            "routes_used": len(routes_data),
        }
    
    def apply_preferences_to_scores(self, routes_analysis):
        """Apply user preferences to route scoring"""
        prefs = self.preferences
        
        # Filter out avoided routes
        filtered_routes = [r for r in routes_analysis 
                          if r["name"] not in prefs.get("avoid_routes", [])]
        
        # Filter by max commute time
        if prefs["max_commute_time"]:
            filtered_routes = [r for r in filtered_routes 
                             if r["eta"] <= prefs["max_commute_time"]]
        
        # Filter by safety threshold
        if prefs["safety_threshold"]:
            filtered_routes = [r for r in filtered_routes 
                             if r["safety_score"] >= prefs["safety_threshold"]]
        
        # Boost preferred routes
        for route in filtered_routes:
            if route["name"] in prefs["preferred_routes"]:
                route["user_preference_boost"] = 1.15
            else:
                route["user_preference_boost"] = 1.0
        
        return filtered_routes if filtered_routes else routes_analysis
    
    def get_personalized_weights(self):
        """Get weights for this user"""
        return {
            "safety": self.preferences["safety_weight"],
            "traffic": self.preferences["traffic_weight"],
            "reliability": self.preferences["reliability_weight"],
            "distance": self.preferences["distance_weight"],
        }
    
    def set_quick_preference(self, preference_type):
        """Quick preference presets"""
        presets = {
            "safety_first": (0.50, 0.25, 0.20, 0.05),
            "speed_first": (0.30, 0.45, 0.15, 0.10),
            "balanced": (0.40, 0.35, 0.20, 0.05),
            "reliable": (0.35, 0.30, 0.30, 0.05),
        }
        
        if preference_type in presets:
            s, t, r, d = presets[preference_type]
            self.set_weight_preference(s, t, r, d)
            return f"✓ Set to {preference_type} mode"
        return "Unknown preference type"
    
    def set_weight_preference(self, safety, traffic, reliability, distance):
        """Set scoring weights"""
        self.preferences["safety_weight"] = safety
        self.preferences["traffic_weight"] = traffic
        self.preferences["reliability_weight"] = reliability
        self.preferences["distance_weight"] = distance
        self._save_preferences()
    
    def _save_preferences(self):
        """Save preferences to file"""
        with open(self.preferences_file, 'w') as f:
            json.dump(self.preferences, f, indent=2)
    
    def save_profile(self):
        """Save the user profile"""
        self._save_preferences()
    
    def set_preference(self, key, value):
        """Set a specific preference"""
        self.preferences[key] = value
        self._save_preferences()
    
    @staticmethod
    def load_user_profile(user_id="default"):
        """Load or create user profile"""
        return UserProfile(user_id)
