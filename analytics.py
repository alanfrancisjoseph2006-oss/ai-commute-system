"""
Environmental & Analytics Module
Carbon footprint, statistics, and analytics dashboard
"""

from datetime import datetime
from collections import defaultdict


class EnvironmentalImpact:
    """Calculate and track environmental impact of routes"""
    
    # CO2 emissions in kg per km by vehicle type
    CO2_EMISSIONS = {
        "car": 0.21,         # Average car (2.3 kg per 10km)
        "suv": 0.27,         # SUV (heavier, more emissions)
        "electric": 0.05,    # EV with grid electricity
        "transit": 0.04,     # Bus/train per km per passenger
        "bike": 0.0,         # Zero emissions
    }
    
    def calculate_route_carbon(self, route, vehicle_type="car"):
        """Calculate CO2 for a route"""
        distance = route.get("distance", 0)
        emission_factor = self.CO2_EMISSIONS.get(vehicle_type, 0.21)
        co2_kg = distance * emission_factor
        
        return {
            "co2_kg": round(co2_kg, 2),
            "co2_lbs": round(co2_kg * 2.205, 2),
            "tree_equivalents": round(co2_kg / 21, 2),  # One tree absorbs ~21kg CO2/year
            "vehicle_type": vehicle_type,
        }
    
    def compare_routes_carbon(self, routes, vehicle_type="car"):
        """Compare carbon footprint across routes"""
        comparisons = []
        for route in routes:
            carbon = self.calculate_route_carbon(route, vehicle_type)
            comparisons.append({
                "route": route["name"],
                **carbon
            })
        
        # Sort by emissions
        comparisons.sort(key=lambda x: x["co2_kg"])
        
        # Calculate savings from best option
        best_co2 = comparisons[0]["co2_kg"]
        for comp in comparisons:
            comp["savings_vs_best"] = round(comp["co2_kg"] - best_co2, 2)
        
        return comparisons
    
    def get_carbon_reduction_tips(self, routes):
        """Provide tips for reducing carbon"""
        tips = []
        
        # Check if transit available
        if any("transit" in r.get("type", "").lower() for r in routes):
            tips.append("💡 Using transit instead of car would save ~80% CO2")
        
        # Check distance
        avg_distance = sum(r.get("distance", 0) for r in routes) / len(routes)
        if avg_distance < 5:
            tips.append("🚴 Your commute is short enough for biking (zero emissions!)")
        
        # Check for carpool potential
        if len(routes) > 1:
            tips.append("👥 Carpooling would split emissions between 2-4 people")
        
        return tips


class CommuteAnalytics:
    """Analytics dashboard and statistics"""
    
    def __init__(self):
        self.metrics = defaultdict(list)
    
    def display_analytics_dashboard(self, user_profile):
        """Show comprehensive analytics"""
        stats = user_profile.get_statistics()
        
        output = "\n" + "=" * 70
        output += "\n  📊 YOUR COMMUTE ANALYTICS DASHBOARD\n"
        output += "=" * 70 + "\n"
        
        if stats["total_commutes"] == 0:
            output += "\n  No commute history yet. Start commuting to see analytics!\n"
            output += "=" * 70 + "\n"
            return output
        
        # Overview
        output += f"Total Commutes: {stats['total_commutes']}\n"
        output += f"Average Time (Actual): {stats['avg_actual_time']} min\n"
        output += f"Average Time (Predicted): {stats['avg_predicted_time']} min\n"
        output += f"Prediction Accuracy: {stats['prediction_accuracy']}%\n"
        output += f"Routes Used: {stats['routes_used']}\n\n"
        
        # Top routes
        output += "📍 FAVORITE ROUTES:\n"
        output += f"  Most Used: {stats['most_used_route']}\n"
        output += f"  Fastest: {stats['fastest_route']}\n\n"
        
        # Time savings
        if stats['avg_actual_time'] < stats['avg_predicted_time']:
            savings = stats['avg_predicted_time'] - stats['avg_actual_time']
            output += f"⏱️  TIME SAVINGS: {savings:.1f} min per commute\n"
            output += f"     Over {stats['total_commutes']} commutes = {savings * stats['total_commutes']:.0f} min total\n\n"
        
        # Preferences
        prefs = user_profile.preferences
        output += "⚙️  YOUR PREFERENCES:\n"
        output += f"  Safety: {prefs['safety_weight']*100:.0f}% | "
        output += f"Traffic: {prefs['traffic_weight']*100:.0f}% | "
        output += f"Reliability: {prefs['reliability_weight']*100:.0f}%\n"
        
        if prefs['preferred_routes']:
            output += f"  Preferred Routes: {', '.join(prefs['preferred_routes'][:3])}\n"
        
        if prefs['avoid_areas']:
            output += f"  Avoid Areas: {', '.join(prefs['avoid_areas'][:3])}\n\n"
        
        output += "=" * 70 + "\n"
        return output
    
    def show_carbon_dashboard(self, routes, user_profile=None):
        """Show carbon footprint analytics"""
        env = EnvironmentalImpact()
        comparisons = env.compare_routes_carbon(routes, "car")
        
        output = "\n" + "=" * 70
        output += "\n  🌱 ENVIRONMENTAL IMPACT ANALYSIS\n"
        output += "=" * 70 + "\n"
        
        for comp in comparisons:
            bar_length = int(comp["co2_kg"])
            bar = "█" * min(bar_length, 20) + "░" * max(0, 20 - bar_length)
            output += f"{comp['route']:35} | {bar} {comp['co2_kg']} kg CO2\n"
        
        output += "\n💚 SAVINGS BREAKDOWN:\n"
        best = comparisons[0]
        worst = comparisons[-1]
        output += f"  Cleanest Route: {best['route']} ({best['co2_kg']} kg)\n"
        output += f"  Highest Emissions: {worst['route']} ({worst['co2_kg']} kg)\n"
        output += f"  Maximum Savings: {worst['co2_kg'] - best['co2_kg']:.2f} kg CO2 ({worst['savings_vs_best']} kg)\n\n"
        
        output += f"🌳 TREE EQUIVALENTS (one tree absorbs ~21kg CO2/year):\n"
        for comp in comparisons[:2]:
            output += f"  {comp['route']}: {comp['tree_equivalents']} trees needed\n"
        
        output += "\n" + "=" * 70 + "\n"
        return output
    
    def show_time_breakdown(self, routes):
        """Show time breakdown for routes"""
        output = "\n" + "=" * 40
        output += "\n  ⏱️  TIME BREAKDOWN\n"
        output += "=" * 40 + "\n"
        
        for route in routes:
            output += f"\n{route['name']}\n"
            output += f"  Base Time: {route.get('base_time', '?')} min\n"
            output += f"  Congestion Factor: {route.get('congestion_factor', 1.0)}x\n"
            output += f"  Final ETA: {route['eta']} min\n"
            
            if 'traffic_issues' in route and route['traffic_issues']:
                output += f"  Issues: {', '.join(route['traffic_issues'])}\n"
        
        output += "\n" + "=" * 40 + "\n"
        return output
    
    def calculate_commute_health_score(self, user_profile):
        """Score overall commute habits"""
        stats = user_profile.get_statistics()
        
        if stats['total_commutes'] == 0:
            return {"score": 0, "grade": "N/A", "feedback": "Start commuting to get a health score"}
        
        # Factors:
        # - Prediction accuracy (how well AI learns you)
        # - Consistency (using same routes)
        # - Time optimization (not overshooting estimates)
        
        accuracy = stats['prediction_accuracy']
        
        # Consistency bonus
        consistency = stats['routes_used']
        consistency_bonus = max(0, 20 - (consistency * 5))  # Fewer routes = more consistent
        
        score = accuracy + consistency_bonus
        score = min(100, max(0, score))
        
        grade = "A+" if score >= 95 else "A" if score >= 90 else "B+" if score >= 85 else "B" if score >= 80 else "C"
        
        return {
            "score": round(score),
            "grade": grade,
            "accuracy": round(accuracy),
            "consistency_bonus": round(consistency_bonus),
            "total_commutes": stats['total_commutes'],
        }


class NotificationSystem:
    """Smart notifications for commuters"""
    
    def __init__(self, user_profile):
        self.user_profile = user_profile
        self.pending_notifications = []
    
    def check_alerts(self, recommendation, real_time_data):
        """Generate relevant notifications"""
        alerts = []
        user_prefs = self.user_profile.preferences
        
        if not user_prefs.get("notification_enabled"):
            return alerts
        
        # Alert 1: Time to leave
        eta = recommendation["route"]["eta"]
        alerts.append({
            "type": "time_to_leave",
            "level": "high",
            "message": f"⏰ LEAVE NOW! ETA is {eta} minutes",
            "action": "Leave immediately to arrive on time"
        })
        
        # Alert 2: Unusual delay
        predicted = recommendation["route"]["eta"]
        historical_avg = 25  # Would come from user history
        if predicted > historical_avg * 1.3:
            alerts.append({
                "type": "unusual_delay",
                "level": "medium",
                "message": f"⚠️  Unusual delay today (+{predicted - historical_avg} min)",
                "reason": "Higher than your typical commute"
            })
        
        # Alert 3: Safety warning
        if recommendation["route"]["safety_score"] < 70:
            alerts.append({
                "type": "safety_warning",
                "level": "high",
                "message": "⚠️  Lower safety score on this route",
                "action": "Consider alternative routes in sidebar"
            })
        
        # Alert 4: Incident on usual route
        for incident in real_time_data.get("incidents", []):
            alerts.append({
                "type": "incident_detected",
                "level": "high",
                "message": f"🚨 {incident['type'].upper()} on {incident['route']}",
                "impact": f"+{incident['impact_minutes']} minutes"
            })
        
        # Alert 5: Weather impact
        if real_time_data.get("weather", {}).get("road_hazard"):
            alerts.append({
                "type": "weather_hazard",
                "level": "medium",
                "message": f"🌦️  {real_time_data['weather']['condition'].upper()} conditions",
                "impact": f"{real_time_data['weather']['impact_multiplier']}x delay factor"
            })
        
        return alerts
    
    def display_notifications(self, alerts):
        """Format and display notifications"""
        if not alerts:
            return ""
        
        output = "\n" + "=" * 60
        output += "\n  🔔 SMART ALERTS FOR YOUR COMMUTE\n"
        output += "=" * 60 + "\n"
        
        # Group by level
        high = [a for a in alerts if a.get("level") == "high"]
        medium = [a for a in alerts if a.get("level") == "medium"]
        
        for alert in high:
            output += f"\n🔴 {alert['message']}\n"
            if 'reason' in alert:
                output += f"   Reason: {alert['reason']}\n"
            if 'action' in alert:
                output += f"   Action: {alert['action']}\n"
            if 'impact' in alert:
                output += f"   Impact: {alert['impact']}\n"
        
        for alert in medium:
            output += f"\n🟡 {alert['message']}\n"
            if 'impact' in alert:
                output += f"   Impact: {alert['impact']}\n"
        
        output += "\n" + "=" * 60 + "\n"
        return output
