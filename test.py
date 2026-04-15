"""
Simple test script to verify the system works end-to-end
"""

import sys
from data_simulator import get_real_time_data
from route_analyzer import RouteAnalyzer, calculate_recommendation


def test_system():
    """Quick test of the AI system"""
    print("Testing AI Commute Assistant...\n")
    
    # Test 1: Data simulation
    print("✓ Test 1: Real-time data simulation")
    try:
        data = get_real_time_data("09:00")
        assert data["traffic"] is not None
        assert data["incidents"] is not None
        assert data["safety"] is not None
        assert data["weather"] is not None
        print("  ✅ Real-time data generation works\n")
    except Exception as e:
        print(f"  ❌ Failed: {e}\n")
        return False
    
    # Test 2: Route analysis
    print("✓ Test 2: Route analysis engine")
    try:
        analyzer = RouteAnalyzer("Point A", "Point B", "09:00")
        routes = analyzer.analyze_routes(data)
        assert len(routes) > 0
        assert all(r["safety_score"] for r in routes)
        assert all(r["eta"] for r in routes)
        print(f"  ✅ Analyzed {len(routes)} routes successfully\n")
    except Exception as e:
        print(f"  ❌ Failed: {e}\n")
        return False
    
    # Test 3: Recommendation engine
    print("✓ Test 3: AI recommendation engine")
    try:
        rec = calculate_recommendation(routes, data, "09:00")
        assert rec["route"] is not None
        assert rec["confidence"] > 0
        assert rec["decision"] is not None
        print(f"  ✅ Generated recommendation with {rec['confidence']}% confidence\n")
    except Exception as e:
        print(f"  ❌ Failed: {e}\n")
        return False
    
    # Test 4: Different time periods
    print("✓ Test 4: Time-based adaptation")
    try:
        for test_time in ["07:30", "12:00", "18:30", "23:00"]:
            data = get_real_time_data(test_time)
            analyzer = RouteAnalyzer("A", "B", test_time)
            routes = analyzer.analyze_routes(data)
            rec = calculate_recommendation(routes, data, test_time)
            assert rec["route"]["name"] is not None
        print("  ✅ System adapts to different times of day\n")
    except Exception as e:
        print(f"  ❌ Failed: {e}\n")
        return False
    
    print("=" * 50)
    print("✅ ALL TESTS PASSED - System is ready!")
    print("=" * 50)
    print("\nRun 'python commute_ai.py' for interactive mode")
    print("Run 'python demo.py' to see demo scenarios\n")
    
    return True


if __name__ == "__main__":
    success = test_system()
    sys.exit(0 if success else 1)
