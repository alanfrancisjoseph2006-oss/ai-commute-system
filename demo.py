"""
Demo & Testing Script - Run AI Commute Assistant with predefined scenarios
Shows the system in action without user input
"""

from datetime import datetime
from data_simulator import get_real_time_data
from route_analyzer import RouteAnalyzer, calculate_recommendation


def demo_scenario(start, destination, time_str, scenario_name):
    """Run a demo scenario"""
    
    print("\n" + "=" * 70)
    print(f"  SCENARIO: {scenario_name}")
    print("=" * 70)
    print(f"  Route: {start} → {destination}")
    print(f"  Time: {time_str}")
    print("=" * 70 + "\n")
    
    try:
        # Fetch real-time data
        real_time_data = get_real_time_data(time_str)
        
        # Analyze routes
        analyzer = RouteAnalyzer(start, destination, time_str)
        routes = analyzer.analyze_routes(real_time_data)
        
        # Get recommendation
        rec = calculate_recommendation(routes, real_time_data, time_str)
        
        # Display results
        print(f"✓ RECOMMENDED: {rec['route']['name']}")
        print(f"  ETA: {rec['route']['eta']} minutes")
        print(f"  Safety Score: {rec['route']['safety_score']}/100")
        print(f"  Confidence: {rec['confidence']}%\n")
        
        print("Why this route?")
        for reason in rec['route']['reasoning']:
            print(f"  • {reason}")
        
        if rec['alerts']:
            print("\nActive Alerts:")
            for alert in rec['alerts']:
                print(f"  ⚠️  {alert}")
        
        print(f"\nDecision: {rec['decision']}")
        
        # Show all options
        print("\nAll Option Scores:")
        for route in rec['all_routes']:
            bar_length = int(route['safety_score'] / 5)
            safety_bar = "█" * bar_length + "░" * (20 - bar_length)
            print(f"  {route['name']:40} | Safety {safety_bar} {route['safety_score']}/100 | ETA {route['eta']}m")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def main():
    """Run demo scenarios"""
    
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "AI COMMUTE ASSISTANT - LIVE DEMO" + " " * 21 + "║")
    print("║" + " " * 68 + "║")
    print("║" + " Testing real-time route safety and efficiency analysis" + " " * 10 + "║")
    print("╚" + "=" * 68 + "╝")
    
    # Scenario 1: Morning Rush Hour
    demo_scenario(
        "Downtown Station",
        "Tech Park",
        "08:30",
        "Morning Rush Hour (8:30 AM) - Heavy Congestion"
    )
    
    # Scenario 2: Afternoon - Low Traffic
    demo_scenario(
        "Office Tower",
        "Airport",
        "14:00",
        "Afternoon Commute (2:00 PM) - Light Traffic"
    )
    
    # Scenario 3: Evening Peak with incidents
    demo_scenario(
        "University District",
        "Downtown Station",
        "18:15",
        "Evening Peak (6:15 PM) - Heavy Congestion + Incidents"
    )
    
    # Scenario 4: Late Night
    demo_scenario(
        "Tech Park",
        "Residential Area",
        "22:30",
        "Late Night (10:30 PM) - Minimal Traffic, Safety Focus"
    )
    
    print("\n" + "=" * 70)
    print("  Demo complete! Run 'python commute_ai.py' for interactive mode.")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
