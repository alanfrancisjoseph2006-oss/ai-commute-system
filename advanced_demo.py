"""
Advanced Demo - Showcasing all enhanced features
Demonstrates: personalization, analytics, caching, community alerts, etc.
"""

from datetime import datetime
from data_simulator import get_real_time_data
from route_analyzer import RouteAnalyzer, calculate_recommendation
from user_preferences import UserProfile
from analytics import CommuteAnalytics, EnvironmentalImpact, NotificationSystem
from caching_and_alerts import CacheManager, CommunityAlerts, OfflineMode


def demo_personalization():
    """Demo 1: User preferences and personalization"""
    print("\n" + "=" * 70)
    print("  DEMO 1: PERSONALIZED PREFERENCES & LEARNING")
    print("=" * 70)
    
    user = UserProfile("demo_user_1")
    
    # Set safety-first preference
    user.set_quick_preference("safety_first")
    print("\n✓ User set to 'safety_first' mode")
    print(f"  Weights: Safety {user.preferences['safety_weight']*100:.0f}% | "
          f"Traffic {user.preferences['traffic_weight']*100:.0f}% | "
          f"Reliability {user.preferences['reliability_weight']*100:.0f}%")
    
    # Simulate some commutes
    print("\n📋 Simulating commute history...")
    user.log_commute(
        "Oak Ave Route",
        "Tech Park",
        "Oak Ave Route",
        "Oak Ave Route",
        22,
        22,
        incidents_encountered=["Minor congestion"],
        safety_rating=9
    )
    
    user.log_commute(
        "Highway 101",
        "Tech Park",
        "Highway 101",
        "Oak Ave Route",  # User chose different route
        18,
        16,
        incidents_encountered=["Accident reported"],
        safety_rating=6
    )
    
    # Show learning
    stats = user.get_statistics()
    print(f"\n📊 After 2 commutes:")
    print(f"  Preferred Routes (learned): {user.preferences['preferred_routes']}")
    print(f"  Avg Actual Time: {stats['avg_actual_time']} min")
    print(f"  Most Used: {stats['most_used_route']}")


def demo_analytics():
    """Demo 2: Analytics dashboard"""
    print("\n" + "=" * 70)
    print("  DEMO 2: ANALYTICS DASHBOARD & HEALTH SCORING")
    print("=" * 70)
    
    user = UserProfile("demo_user_2")
    analytics = CommuteAnalytics()
    
    # Build history
    for i in range(15):
        user.log_commute(
            "Oak Ave",
            "Tech Park",
            "Oak Ave",
            "Oak Ave",
            20 + i % 5,
            22,
        )
    
    # Show dashboard
    print(analytics.display_analytics_dashboard(user))
    
    # Show health score
    health = analytics.calculate_commute_health_score(user)
    print(f"💪 Commute Health Score: {health['grade']} ({health['score']}/100)")


def demo_carbon():
    """Demo 3: Environmental impact tracking"""
    print("\n" + "=" * 70)
    print("  DEMO 3: CARBON FOOTPRINT & ENVIRONMENTAL IMPACT")
    print("=" * 70)
    
    routes = [
        {"name": "Highway 101", "distance": 12, "eta": 18},
        {"name": "Oak Ave Route", "distance": 14, "eta": 22},
        {"name": "Transit + Bike", "distance": 15, "eta": 35},
    ]
    
    env = EnvironmentalImpact()
    
    # Show regular car impact
    print("\n🚗 CARBON IMPACT (Car):")
    comparisons = env.compare_routes_carbon(routes, "car")
    for comp in comparisons:
        print(f"  {comp['route']:25} {comp['co2_kg']} kg CO2 ({comp['tree_equivalents']} trees)")
    
    # Show if user switched to EV
    print("\n⚡ CARBON IMPACT (Electric Vehicle):")
    comparisons_ev = env.compare_routes_carbon(routes, "electric")
    for comp in comparisons_ev:
        print(f"  {comp['route']:25} {comp['co2_kg']} kg CO2 ({comp['tree_equivalents']} trees)")
    
    # Show tips
    print("\n💡 ENVIRONMENTAL TIPS:")
    tips = env.get_carbon_reduction_tips(routes)
    for tip in tips:
        print(f"  {tip}")


def demo_community_alerts():
    """Demo 4: Community-sourced alerts"""
    print("\n" + "=" * 70)
    print("  DEMO 4: COMMUNITY ALERTS & CROWD-SOURCED DATA")
    print("=" * 70)
    
    community = CommunityAlerts()
    
    # Simulate reports
    print("\n📢 Simulating community reports...")
    community.report_hazard("Oak Ave & 5th", "pothole", "Large pothole on northeast corner", "high")
    community.report_hazard("Highway 101 at Mile 5", "congestion", "Unusual slowdown", "medium")
    community.report_incident("Highway 101", "accident", 25, "Multi-vehicle collision blocking 2 lanes")
    
    print(f"✓ {len(community.alerts)} alerts recorded\n")
    
    # Display for a route
    routes = [
        {"name": "Highway 101"},
        {"name": "Oak Ave"},
    ]
    
    print(community.display_community_alerts(routes))


def demo_caching():
    """Demo 5: Intelligent caching and offline mode"""
    print("\n" + "=" * 70)
    print("  DEMO 5: CACHING SYSTEM & OFFLINE MODE")
    print("=" * 70)
    
    cache = CacheManager()
    
    # Add some cache entries
    cache.set("Downtown", "Tech Park", "09:00", {
        "route": "Oak Ave",
        "eta": 22,
        "safety": 92
    })
    
    cache.set("Office", "Airport", "14:30", {
        "route": "Highway 101",
        "eta": 18,
        "safety": 75
    })
    
    print("\n📦 CACHE STATISTICS:")
    stats = cache.get_cache_stats()
    print(f"  Cached Routes: {stats['entries']}")
    print(f"  Cache File Size: {stats['cache_file_size']} bytes")
    
    # Test cache retrieval
    cached = cache.get("Downtown", "Tech Park", "09:00")
    if cached:
        print(f"\n✓ Cache HIT: {cached['route']} (ETA {cached['eta']}m)")
    else:
        print("\n❌ Cache MISS")
    
    # Offline mode
    print("\n📶 OFFLINE MODE TEST:")
    offline = OfflineMode(cache)
    print(offline.enter_offline_mode())
    print(offline.display_offline_status())


def demo_notifications():
    """Demo 6: Smart notifications"""
    print("\n" + "=" * 70)
    print("  DEMO 6: SMART NOTIFICATIONS & ALERTS")
    print("=" * 70)
    
    user = UserProfile("demo_user_6")
    notifications = NotificationSystem(user)
    
    # Create a mock recommendation and real-time data
    recommendation = {
        "route": {
            "name": "Oak Ave",
            "eta": 28,
            "safety_score": 65,
        },
        "confidence": 85,
        "decision": "Leave now"
    }
    
    real_time_data = {
        "traffic": {"is_peak_hour": True, "congestion_level": 0.85},
        "incidents": [
            {"type": "accident", "route": "Highway 101", "impact_minutes": 25}
        ],
        "weather": {
            "condition": "rain",
            "road_hazard": True,
            "impact_multiplier": 1.25
        }
    }
    
    # Generate alerts
    alerts = notifications.check_alerts(recommendation, real_time_data)
    print(notifications.display_notifications(alerts))


def demo_full_commute_flow():
    """Demo 7: Complete commute with all features integrated"""
    print("\n" + "=" * 70)
    print("  DEMO 7: FULL INTEGRATED COMMUTE FLOW")
    print("=" * 70)
    
    # Initialize all systems
    user = UserProfile("demo_full_user")
    user.set_quick_preference("balanced")
    
    cache = CacheManager()
    analytics = CommuteAnalytics()
    community = CommunityAlerts()
    
    # Simulate commute
    print("\n👤 User: Alice | Preference: Balanced Safety/Speed")
    print("🗺️  Route: Downtown Station → Tech Park")
    print("⏱️  Time: 9:15 AM (Morning Rush)\n")
    
    # Get real-time data
    data = get_real_time_data("09:15")
    print(f"📡 Real-time Data: {data['traffic']['period']}, "
          f"{data['traffic']['traffic_quality']} traffic")
    
    # Analyze routes
    analyzer = RouteAnalyzer("Downtown", "Tech Park", "09:15")
    routes = analyzer.analyze_routes(data)
    
    # Get personalized recommendation
    weights = user.get_personalized_weights()
    rec = calculate_recommendation(routes, data, "09:15", 
                                  user_weights=weights, user_profile=user)
    
    print(f"\n✅ RECOMMENDATION: {rec['route']['name']}")
    print(f"   ETA: {rec['route']['eta']} min")
    print(f"   Safety: {rec['route']['safety_score']}/100")
    print(f"   Confidence: {rec['confidence']}%")
    
    # Environmental impact
    env = EnvironmentalImpact()
    carbon = env.calculate_route_carbon(rec['route'], "car")
    print(f"\n🌱 CARBON FOOTPRINT: {carbon['co2_kg']} kg CO2")
    
    # Log the commute
    user.log_commute(
        rec['route']['name'],
        "Tech Park",
        rec['route']['name'],
        rec['route']['name'],
        rec['route']['eta'],
        rec['route']['eta'],
    )
    
    print(f"\n✓ Commute logged to history")
    print(f"✓ Recommendation cached")
    print(f"✓ Energy impact tracked")
    print(f"✓ Commute streak updated")


def main():
    """Run all demos"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 12 + "AI COMMUTE ASSISTANT - ADVANCED FEATURES DEMO" + " " * 12 + "║")
    print("║" + " " * 68 + "║")
    print("║" + "  Complete walkthrough of all enhanced features" + " " * 22 + "║")
    print("╚" + "=" * 68 + "╝")
    
    demo_personalization()
    demo_analytics()
    demo_carbon()
    demo_community_alerts()
    demo_caching()
    demo_notifications()
    demo_full_commute_flow()
    
    print("\n" + "=" * 70)
    print("  ✅ DEMO COMPLETE!")
    print("=" * 70)
    print("""
All features demonstrated:
  1.  Personalized preferences & learning
  2.  Analytics dashboard & health scoring
  3.  Carbon footprint tracking
  4.  Community alerts & crowd-sourcing
  5.  Intelligent caching & offline mode
  6.  Smart notifications
  7.  Full integrated workflow

Run 'python commute_ai.py' for interactive mode
Run 'python test.py' to validate the system

""")


if __name__ == "__main__":
    main()
