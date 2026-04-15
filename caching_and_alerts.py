"""
Caching System & Community Alerts
Reduce API calls and crowd-sourced real-time data
"""

import json
from datetime import datetime, timedelta
from pathlib import Path


class CacheManager:
    """Intelligent caching to reduce API calls and enable offline mode"""
    
    def __init__(self, cache_dir=".cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_file = self.cache_dir / "route_cache.json"
        self.offline_mode = False
        self.cache_ttl = 600  # 10 minutes
        self.cache = self._load_cache()
    
    def _load_cache(self):
        """Load cache from file"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        """Save cache to file"""
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f, indent=2)
    
    def get_cache_key(self, origin, destination, current_time):
        """Generate cache key"""
        # Round time to 5-minute intervals
        hour, minute = current_time.split(":")
        rounded_minute = (int(minute) // 5) * 5
        rounded_time = f"{hour}:{rounded_minute:02d}"
        
        return f"{origin}|{destination}|{rounded_time}"
    
    def get(self, origin, destination, current_time):
        """Get cached result if available and fresh"""
        key = self.get_cache_key(origin, destination, current_time)
        
        if key not in self.cache:
            return None
        
        cached = self.cache[key]
        timestamp = datetime.fromisoformat(cached["timestamp"])
        
        # Check if cache is still fresh
        if datetime.now() - timestamp > timedelta(seconds=self.cache_ttl):
            return None  # Cache expired
        
        return cached["data"]
    
    def set(self, origin, destination, current_time, data):
        """Cache a result"""
        key = self.get_cache_key(origin, destination, current_time)
        self.cache[key] = {
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        self._save_cache()
    
    def clear_old_entries(self):
        """Remove expired cache entries"""
        now = datetime.now()
        keys_to_delete = []
        
        for key, value in self.cache.items():
            timestamp = datetime.fromisoformat(value["timestamp"])
            if now - timestamp > timedelta(hours=24):  # Delete 24-hour-old entries
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            del self.cache[key]
        
        self._save_cache()
    
    def enable_offline_mode(self):
        """Enable offline mode (use cache only)"""
        self.offline_mode = True
    
    def disable_offline_mode(self):
        """Disable offline mode"""
        self.offline_mode = False
    
    def get_cache_stats(self):
        """Get cache statistics"""
        return {
            "entries": len(self.cache),
            "offline_mode": self.offline_mode,
            "cache_file_size": self.cache_file.stat().st_size if self.cache_file.exists() else 0,
        }


class CommunityAlerts:
    """Crowd-sourced real-time alerts from commuters"""
    
    def __init__(self):
        self.alerts_dir = Path(".community_alerts")
        self.alerts_dir.mkdir(exist_ok=True)
        self.alerts_file = self.alerts_dir / "alerts.json"
        self.alerts = self._load_alerts()
    
    def _load_alerts(self):
        """Load community alerts"""
        if self.alerts_file.exists():
            try:
                with open(self.alerts_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_alerts(self):
        """Save alerts to file"""
        with open(self.alerts_file, 'w') as f:
            json.dump(self.alerts, f, indent=2)
    
    def report_hazard(self, location, hazard_type, description, severity="medium"):
        """User reports a hazard"""
        alert = {
            "timestamp": datetime.now().isoformat(),
            "location": location,
            "type": hazard_type,  # "pothole", "accident", "congestion", "broken_light", etc.
            "description": description,
            "severity": severity,  # low, medium, high
            "upvotes": 1,
            "reports": 1,
        }
        self.alerts.append(alert)
        self._save_alerts()
        return f"✓ Alert reported: {hazard_type} at {location}"
    
    def get_alerts_for_location(self, location, hours=1):
        """Get recent alerts for a location"""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        relevant = [
            a for a in self.alerts
            if location.lower() in a["location"].lower() and
            datetime.fromisoformat(a["timestamp"]) > cutoff
        ]
        
        # Sort by severity and recency
        severity_rank = {"high": 3, "medium": 2, "low": 1}
        relevant.sort(key=lambda x: (
            severity_rank.get(x["severity"], 0),
            x["reports"]
        ), reverse=True)
        
        return relevant
    
    def upvote_alert(self, alert_index):
        """Upvote an alert (increase trust)"""
        if 0 <= alert_index < len(self.alerts):
            self.alerts[alert_index]["upvotes"] += 1
            self._save_alerts()
    
    def report_incident(self, route, incident_type, impact_minutes, description=""):
        """Report an incident on a route"""
        alert = {
            "timestamp": datetime.now().isoformat(),
            "route": route,
            "type": incident_type,
            "impact_minutes": impact_minutes,
            "description": description,
            "reports": 1,
        }
        self.alerts.append(alert)
        self._save_alerts()
        return f"✓ Incident reported on {route}"
    
    def display_community_alerts(self, routes):
        """Show community alerts for current routes"""
        all_alerts = []
        
        for route in routes:
            alerts = self.get_alerts_for_location(route["name"], hours=2)
            if alerts:
                all_alerts.extend([(route["name"], a) for a in alerts])
        
        if not all_alerts:
            return "\n✓ No community alerts for your routes\n"
        
        output = "\n" + "=" * 70
        output += "\n  👥 COMMUNITY ALERTS (Crowd-Sourced)\n"
        output += "=" * 70 + "\n"
        
        for route_name, alert in all_alerts:
            output += f"\n{route_name}: "
            output += f"{alert['type'].upper()} - {alert.get('description', 'No details')}\n"
            output += f"  Severity: {alert.get('severity', 'unknown')}\n"
            output += f"  Reports: {alert.get('reports', 1)} | "
            output += f"Upvotes: {alert.get('upvotes', 0)}\n"
        
        output += "\n" + "=" * 70 + "\n"
        return output


class OfflineMode:
    """Support for offline usage with cached data"""
    
    def __init__(self, cache_manager):
        self.cache = cache_manager
        self.is_offline = False
    
    def enter_offline_mode(self):
        """Enter offline mode with last known good state"""
        self.is_offline = True
        self.cache.enable_offline_mode()
        return "✓ Offline mode enabled. Using cached routes and data."
    
    def exit_offline_mode(self):
        """Exit offline mode and sync"""
        self.is_offline = False
        self.cache.disable_offline_mode()
        return "✓ Back online. Syncing fresh data..."
    
    def get_last_known_recommendation(self):
        """Retrieve last successful recommendation while offline"""
        if not self.cache.cache:
            return None
        
        # Find most recent entry
        most_recent = max(
            self.cache.cache.items(),
            key=lambda x: x[1].get("timestamp", "")
        )
        
        return most_recent[1].get("data")
    
    def display_offline_status(self):
        """Show offline mode information"""
        output = "\n" + "=" * 50
        output += "\n  📶 OFFLINE MODE STATUS\n"
        output += "=" * 50 + "\n"
        output += f"Mode: {'OFFLINE' if self.is_offline else 'ONLINE'}\n"
        output += f"Cached Recommendations: {len(self.cache.cache)}\n"
        
        if self.cache.cache:
            latest = max(
                self.cache.cache.values(),
                key=lambda x: x.get("timestamp", "")
            )
            output += f"Latest Cache: {latest.get('timestamp', 'unknown')}\n"
        
        output += "=" * 50 + "\n"
        return output
