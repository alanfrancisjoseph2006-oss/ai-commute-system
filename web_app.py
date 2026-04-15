"""
AI Commute Assistant - Web Frontend
Flask-based web application for the AI Commute System
"""

from flask import Flask, render_template, request, jsonify
from datetime import datetime
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_simulator import RealTimeDataSimulator
from route_analyzer import RouteAnalyzer
from user_preferences import UserProfile
from analytics import CommuteAnalytics, EnvironmentalImpact
from caching_and_alerts import CacheManager, CommunityAlerts

app = Flask(__name__)

# Initialize core components
data_simulator = RealTimeDataSimulator()
cache_manager = CacheManager()
community_alerts = CommunityAlerts()

@app.route('/')
def home():
    """Home page with main interface"""
    return render_template('index.html')

@app.route('/get_recommendation', methods=['POST'])
def get_recommendation():
    """API endpoint for getting route recommendations"""
    try:
        data = request.get_json()

        origin = data.get('origin', 'Home')
        destination = data.get('destination', 'Work')
        time_of_day = data.get('time_of_day', 'morning')
        commute_mode = data.get('commute_mode', 'driving')
        user_id = data.get('user_id', 'default')

        # Get user preferences
        preferences = UserProfile.load_user_profile(user_id)

        # Get real-time data
        current_time = datetime.now().strftime("%H:%M")
        real_time_data = data_simulator.get_all_data(current_time)

        # Analyze routes
        route_analyzer = RouteAnalyzer(origin, destination, datetime.now())
        routes = route_analyzer.analyze_routes(real_time_data, commute_mode)

        # Get personalized recommendation
        recommendation = route_analyzer.get_ai_recommendation(routes, real_time_data, preferences, current_time)

        # Cache the result
        cache_key = f"{origin}_{destination}_{time_of_day}"
        cache_manager.set(cache_key, recommendation, ttl=600)  # 10 minutes

        # Log commute for analytics
        preferences.log_commute(origin, destination, recommendation['route']['duration'])

        return jsonify({
            'success': True,
            'recommendation': recommendation,
            'routes': routes,
            'real_time_data': {
                'traffic': real_time_data['traffic'],
                'weather': real_time_data['weather'],
                'roadblocks': real_time_data.get('roadblocks', [])
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/get_analytics')
def get_analytics():
    """Get user analytics data"""
    user_id = request.args.get('user_id', 'default')
    try:
        preferences = UserProfile.load_user_profile(user_id)
        analytics = CommuteAnalytics(preferences.commute_history)

        dashboard_data = analytics.generate_dashboard()

        return jsonify({
            'success': True,
            'analytics': dashboard_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/get_alerts')
def get_alerts():
    """Get community alerts"""
    try:
        alerts = community_alerts.get_active_alerts()
        return jsonify({
            'success': True,
            'alerts': alerts
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/report_roadblock', methods=['POST'])
def report_roadblock():
    """Report a roadblock or pedestrian hazard"""
    try:
        data = request.get_json()
        location = data.get('location', 'unknown location')
        hazard_type = data.get('hazard_type', 'roadblock')
        description = data.get('description', '')
        severity = data.get('severity', 'medium')

        message = community_alerts.report_hazard(location, hazard_type, description, severity)
        return jsonify({
            'success': True,
            'message': message
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/update_preferences', methods=['POST'])
def update_preferences():
    """Update user preferences"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'default')

        preferences = UserProfile.load_user_profile(user_id)

        # Update preferences
        if 'max_duration' in data:
            preferences.set_preference('max_duration', data['max_duration'])
        if 'avoid_highways' in data:
            preferences.set_preference('avoid_highways', data['avoid_highways'])
        if 'eco_friendly' in data:
            preferences.set_preference('eco_friendly', data['eco_friendly'])

        preferences.save_profile()

        return jsonify({
            'success': True,
            'message': 'Preferences updated successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)