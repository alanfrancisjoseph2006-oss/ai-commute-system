"""
AI Commute Assistant - Main Engine
Analyzes routes for safety and efficiency in <2 seconds
Enhanced with personalization, analytics, and community features
"""

import sys
from datetime import datetime
from data_simulator import get_real_time_data
from route_analyzer import RouteAnalyzer, calculate_recommendation
from user_preferences import UserProfile
from analytics import CommuteAnalytics, EnvironmentalImpact, NotificationSystem
from caching_and_alerts import CacheManager, CommunityAlerts, OfflineMode


def format_output(recommendation, routes_analysis):
    """Format AI recommendation for user display"""
    
    best_route = recommendation["route"]
    confidence = recommendation["confidence"]
    
    output = "\n" + "=" * 60
    output += "\n  🚗 AI COMMUTE ASSISTANT - SMART ROUTE RECOMMENDATION\n"
    output += "=" * 60 + "\n"
    
    # Main recommendation
    output += f"\n✓ RECOMMENDED ROUTE: {best_route['name']}\n"
    output += f"  └─ ETA: {best_route['eta']} minutes\n"
    output += f"  └─ Safety Score: {best_route['safety_score']}/100\n"
    output += f"  └─ Congestion: {best_route['congestion_level']}\n"
    output += f"  └─ Confidence: {confidence}%\n"
    
    # Why this route
    output += f"\n📊 WHY THIS ROUTE?\n"
    for reason in best_route['reasoning']:
        output += f"  • {reason}\n"
    
    # Alternative routes
    output += f"\n📍 ALTERNATIVE OPTIONS:\n"
    other_routes = [r for r in routes_analysis if r['name'] != best_route['name']]
    for i, alt in enumerate(other_routes[:2], 1):
        output += f"  {i}. {alt['name']}: {alt['eta']} min, "
        output += f"Safety {alt['safety_score']}/100, {alt['congestion_level']}\n"
    
    # Alerts
    if recommendation.get("alerts"):
        output += f"\n⚠️  ACTIVE ALERTS\n"
        for alert in recommendation["alerts"]:
            output += f"  • {alert}\n"
    
    # Final decision
    output += f"\n🎯 DECISION: {recommendation['decision']}\n"
    output += "=" * 60 + "\n"
    
    return output


def get_user_input():
    """Collect commute details from user"""
    print("\n" + "=" * 70)
    print("  🚗 AI COMMUTE ASSISTANT - ADVANCED ROUTE OPTIMIZER")
    print("=" * 70)
    print("\nOptions: 'commute', 'preferences', 'analytics', 'alerts', 'offline', 'help', 'quit'")
    
    action = input("\nWhat would you like to do? (default: commute): ").strip().lower()
    
    if not action or action == "commute":
        start = input("Enter starting point: ").strip()
        destination = input("Enter destination: ").strip()
        
        now = datetime.now()
        default_time = now.strftime("%H:%M")
        time_input = input(f"Enter current time HH:MM (default {default_time}): ").strip()
        
        if not time_input:
            time_input = default_time
        
        return "commute", start, destination, time_input
    
    elif action == "preferences":
        return "preferences", None, None, None
    elif action == "analytics":
        return "analytics", None, None, None
    elif action == "alerts":
        return "alerts", None, None, None
    elif action == "offline":
        return "offline", None, None, None
    elif action == "help":
        return "help", None, None, None
    elif action == "quit":
        return "quit", None, None, None
    else:
        return "commute", None, None, None


def show_help():
    """Display help information"""
    output = "\n" + "=" * 70
    output += "\n  📖 HELP - AI COMMUTE ASSISTANT\n"
    output += "=" * 70 + "\n"
    output += """
COMMANDS:
  commute      - Get route recommendation for your commute
  preferences  - Manage your preferences and learning history
  analytics    - View your commute analytics dashboard
  alerts       - Report or view community alerts
  offline      - Enable/disable offline mode
  help         - Show this help
  quit         - Exit the application

QUICK PREFERENCE SETTINGS:
  safety_first  - Prioritize safety (50% weight)
  speed_first   - Prioritize speed (45% weight)
  balanced      - Default balanced mode (40/35/20/5)
  reliable      - Prioritize reliability (35/30/30/5)

EXAMPLES:
  - "I prefer scenic routes"
  - "Avoid downtown area"
  - "What's my commute health?"
  - "Show me carbon impact"

FEATURES:
  ✓ Personalized route recommendations
  ✓ Real-time incident alerts
  ✓ Carbon footprint tracking
  ✓ Community-sourced hazard reports
  ✓ Commute history & analytics
  ✓ Offline mode with caching
  ✓ Smart notifications

"""
    print(output)


def handle_preferences(user_profile):
    """Handle preference management"""
    output = "\n" + "=" * 70
    output += "\n  ⚙️  PREFERENCE MANAGEMENT\n"
    output += "=" * 70 + "\n"
    output += """
Options:
  1. Set quick mode (safety_first, speed_first, balanced, reliable)
  2. View current preferences
  3. Add preferred routes
  4. Add areas to avoid
  5. Set maximum commute time
  6. View commute history
  
Enter choice (1-6) or 'back': """
    
    choice = input(output).strip()
    
    if choice == "1":
        mode = input("Enter mode (safety_first/speed_first/balanced/reliable): ").strip()
        result = user_profile.set_quick_preference(mode)
        print(f"\n{result}")
    
    elif choice == "2":
        prefs = user_profile.preferences
        print(f"\n📋 Your Preferences:")
        print(f"  Safety Weight: {prefs['safety_weight']*100:.0f}%")
        print(f"  Traffic Weight: {prefs['traffic_weight']*100:.0f}%")
        print(f"  Reliability Weight: {prefs['reliability_weight']*100:.0f}%")
        print(f"  Distance Weight: {prefs['distance_weight']*100:.0f}%")
        print(f"  Preferred Routes: {', '.join(prefs['preferred_routes']) or 'None'}")
        print(f"  Avoid Areas: {', '.join(prefs['avoid_areas']) or 'None'}")
        print(f"  Max Commute: {prefs['max_commute_time']} min")
        print(f"  Safety Threshold: {prefs['safety_threshold']}/100")
    
    elif choice == "3":
        route = input("Enter route name to prefer: ").strip()
        if route:
            user_profile.preferences['preferred_routes'].append(route)
            user_profile.save_preferences()
            print(f"✓ Added {route} to preferred routes")
    
    elif choice == "4":
        area = input("Enter area to avoid: ").strip()
        if area:
            user_profile.preferences['avoid_areas'].append(area)
            user_profile.save_preferences()
            print(f"✓ Added {area} to avoid list")
    
    elif choice == "5":
        time = input("Enter max commute time (minutes): ").strip()
        try:
            user_profile.set_preference("max_commute_time", int(time))
            print(f"✓ Set maximum commute time to {time} minutes")
        except:
            print("❌ Invalid time format")
    
    elif choice == "6":
        stats = user_profile.get_statistics()
        print(f"\n📈 Your Stats:")
        print(f"  Total Commutes: {stats['total_commutes']}")
        print(f"  Avg Actual Time: {stats['avg_actual_time']} min")
        print(f"  Avg Predicted Time: {stats['avg_predicted_time']} min")
        print(f"  Prediction Accuracy: {stats['prediction_accuracy']}%")
        print(f"  Most Used: {stats['most_used_route']}")
        print(f"  Fastest: {stats['fastest_route']}")
    
    print()


def handle_alerts(community_alerts):
    """Handle community alerts"""
    output = "\n" + "=" * 70
    output += "\n  🚨 COMMUNITY ALERTS\n"
    output += "=" * 70 + "\n"
    output += """
Options:
  1. Report a hazard
  2. Report an incident
  3. View all alerts
  4. Back
  
Enter choice: """
    
    choice = input(output).strip()
    
    if choice == "1":
        location = input("Location: ").strip()
        hazard = input("Hazard type (pothole/congestion/broken_light/etc): ").strip()
        desc = input("Description: ").strip()
        severity = input("Severity (low/medium/high): ").strip()
        result = community_alerts.report_hazard(location, hazard, desc, severity)
        print(f"\n{result}")
    
    elif choice == "2":
        route = input("Route name: ").strip()
        incident = input("Incident type (accident/construction/etc): ").strip()
        impact = input("Impact (minutes delay): ").strip()
        desc = input("Description: ").strip()
        try:
            result = community_alerts.report_incident(route, incident, int(impact), desc)
            print(f"\n{result}")
        except:
            print("❌ Invalid input")
    
    elif choice == "3":
        all_alerts = community_alerts.alerts
        if all_alerts:
            print(f"\n📌 Recent Alerts ({len(all_alerts)} total):")
            for alert in all_alerts[-10:]:  # Last 10
                print(f"  - {alert.get('type', 'unknown').upper()}: {alert.get('location', alert.get('route', 'unknown'))}")
                print(f"    {alert.get('description', alert.get('impact_minutes', 'N/A'))}")
        else:
            print("\n✓ No recent alerts")
    
    print()


def main():
    """Main execution flow with enhanced features"""
    
    # Initialize systems
    cache = CacheManager()
    offline = OfflineMode(cache)
    community_alerts_sys = CommunityAlerts()
    user_profile = UserProfile("default_user")
    analytics = CommuteAnalytics()
    
    try:
        while True:
            action, start, destination, current_time = get_user_input()
            
            if action == "quit":
                print("\n🚗 Safe travels! Goodbye!\n")
                break
            
            elif action == "help":
                show_help()
            
            elif action == "preferences":
                handle_preferences(user_profile)
            
            elif action == "analytics":
                print(analytics.display_analytics_dashboard(user_profile))
                health = analytics.calculate_commute_health_score(user_profile)
                print(f"\n💪 Your Commute Health Score: {health['grade']} ({health['score']}/100)")
                print(f"   Accuracy: {health['accuracy']}% | Consistency: {health['consistency_bonus']}pt bonus")
            
            elif action == "alerts":
                handle_alerts(community_alerts_sys)
            
            elif action == "offline":
                if offline.is_offline:
                    print(offline.exit_offline_mode())
                    cache.disable_offline_mode()
                else:
                    print(offline.enter_offline_mode())
                    cache.enable_offline_mode()
                print(offline.display_offline_status())
            
            elif action == "commute":
                if not start or not destination:
                    continue
                
                print(f"\n⏳ Analyzing routes for {start} → {destination}...")
                print(f"   Current time: {current_time}\n")
                
                # Check cache first
                cached = cache.get(start, destination, current_time)
                if cached:
                    print("📦 Using cached recommendation (recent data)\n")
                    recommendation = cached
                else:
                    # Fetch real-time data
                    real_time_data = get_real_time_data(current_time)
                    
                    # Analyze routes
                    analyzer = RouteAnalyzer(start, destination, current_time)
                    routes_analysis = analyzer.analyze_routes(real_time_data)
                    
                    # Get personalized weights
                    user_weights = user_profile.get_personalized_weights()
                    
                    # Generate recommendation with personalization
                    recommendation = calculate_recommendation(
                        routes_analysis, real_time_data, current_time,
                        user_weights=user_weights,
                        user_profile=user_profile
                    )
                    
                    # Cache the result
                    cache.set(start, destination, current_time, recommendation)
                
                # Display main recommendation
                print(format_output(recommendation, recommendation["all_routes"]))
                
                # Show carbon impact
                env = EnvironmentalImpact()
                print(env.show_carbon_dashboard(recommendation["all_routes"], user_profile))
                
                # Show community alerts for these routes
                print(community_alerts_sys.display_community_alerts(recommendation["all_routes"]))
                
                # Generate notifications
                notifications = NotificationSystem(user_profile)
                alerts = notifications.check_alerts(recommendation, real_time_data)
                print(notifications.display_notifications(alerts))
                
                # Ask to log commute
                log_commute = input("Log this commute when complete? (y/n): ").strip().lower()
                if log_commute == 'y':
                    route_taken = input("Which route did you take? (enter route name or press enter for recommended): ").strip()
                    if not route_taken:
                        route_taken = recommendation["route"]["name"]
                    
                    actual_time = input("Actual commute time (minutes): ").strip()
                    safety_rating = input("Safety rating 1-10 (or press enter to skip): ").strip()
                    
                    try:
                        user_profile.log_commute(
                            recommendation["route"]["name"],
                            destination,
                            recommendation["route"]["name"],
                            route_taken,
                            int(actual_time) if actual_time else recommendation["route"]["eta"],
                            recommendation["route"]["eta"],
                            safety_rating=int(safety_rating) if safety_rating else None
                        )
                        print("✓ Commute logged successfully!")
                    except Exception as e:
                        print(f"Could not log commute: {e}")
                
                # Optional: Show detailed analysis
                show_details = input("Show detailed route analysis? (y/n): ").strip().lower()
                if show_details == 'y':
                    print(analytics.show_time_breakdown(recommendation["all_routes"]))
    
    except KeyboardInterrupt:
        print("\n\nExiting AI Commute Assistant. Safe travels!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
