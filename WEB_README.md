# AI Commute Assistant - Web Frontend

A modern, responsive web interface for the AI Commute System built with Flask and Bootstrap.

## Features

### 🎯 Core Functionality
- **Route Planning**: Input origin/destination and get AI-powered recommendations
- **Real-time Analysis**: Considers traffic, weather, and safety data
- **Personalized Recommendations**: Adapts to user preferences and history

### 🎨 User Interface
- **Modern Design**: Clean, gradient-based UI with Bootstrap 5
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Intuitive Navigation**: Easy-to-use forms and clear visual feedback
- **Interactive Elements**: Hover effects, loading states, and smooth transitions

### 📊 Analytics Dashboard
- **Commute History**: Track your travel patterns
- **Performance Metrics**: Average times, CO2 savings, route preferences
- **Visual Analytics**: Color-coded safety and traffic indicators

### ⚙️ User Preferences
- **Customizable Settings**: Max duration, route preferences, eco-friendly options
- **Quick Presets**: Safety-first, speed-first, balanced modes
- **Persistent Storage**: Settings saved across sessions

### 🚨 Community Alerts
- **Real-time Notifications**: Hazard reports and traffic updates
- **Crowd-sourced Data**: Community-driven safety information
- **Location-based Alerts**: Relevant alerts for your routes

## Getting Started

### Prerequisites
- Python 3.8+
- Flask 2.3.0
- Modern web browser

### Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Web App**:
   ```bash
   python web_app.py
   ```

3. **Open in Browser**:
   Navigate to `http://127.0.0.1:5000`

## Usage

### Planning a Commute
1. Enter your starting point and destination
2. Select the time of day
3. Click "Get Recommendations"
4. Review the AI-suggested route and alternatives

### Viewing Analytics
- Click "Analytics" in the navigation
- See your commute history and statistics
- Track CO2 savings and route preferences

### Managing Preferences
- Click "Preferences" to customize settings
- Set maximum commute time, avoid highways, prefer eco-routes
- Save changes for personalized recommendations

### Checking Alerts
- Click "Alerts" for community safety information
- View active hazards and traffic reports
- Stay informed about route conditions

## Technical Details

### Architecture
- **Backend**: Flask web framework with RESTful API
- **Frontend**: HTML5, CSS3, JavaScript with Bootstrap 5
- **Data Flow**: AJAX requests for dynamic content updates
- **Storage**: JSON-based file storage for user data

### API Endpoints
- `GET /` - Main application page
- `POST /get_recommendation` - Get route recommendations
- `GET /get_analytics` - Retrieve user analytics
- `GET /get_alerts` - Fetch community alerts
- `POST /update_preferences` - Update user settings

### Security Features
- Input validation and sanitization
- Safe file operations
- No sensitive data exposure
- Development server (use production WSGI for deployment)

## Customization

### Styling
The interface uses Bootstrap 5 with custom CSS for:
- Gradient backgrounds
- Card shadows and animations
- Color-coded status indicators
- Responsive breakpoints

### Adding Features
Extend the web app by:
- Adding new API endpoints in `web_app.py`
- Creating new HTML templates
- Enhancing JavaScript functionality
- Integrating additional CSS frameworks

## Deployment

For production deployment:
1. Use a WSGI server (Gunicorn, uWSGI)
2. Configure proper logging
3. Set up SSL certificates
4. Implement user authentication if needed
5. Use a production database instead of file storage

## Browser Support
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Contributing
1. Test changes locally
2. Ensure responsive design
3. Maintain code quality
4. Update documentation

---

**Built with ❤️ for safer, smarter commutes**