#!/usr/bin/env python3
"""
Premium AI Cement Plant Optimizer - Complete E-commerce Style Website
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from flask_cors import CORS
import numpy as np
import pandas as pd
import json
import random
import time
from datetime import datetime, timedelta
import threading
import os
import hashlib
import secrets
import joblib

app = Flask(__name__)
CORS(app)
app.secret_key = secrets.token_hex(16)

# Global variables for real-time data simulation
sensor_data = {
    'temperature': 850,
    'pressure': 2.5,
    'energy_usage': 1200,
    'kiln_speed': 1.2,
    'material_flow': 45,
    'vibration': 0.8,
    'humidity': 35,
    'co2_emissions': 0.8
}

# User management
users = {
    'admin': {'password': 'admin123', 'role': 'admin', 'name': 'Plant Manager', 'avatar': '👨‍💼'},
    'engineer': {'password': 'engineer123', 'role': 'engineer', 'name': 'Senior Engineer', 'avatar': '👨‍🔬'},
    'operator': {'password': 'operator123', 'role': 'operator', 'name': 'Plant Operator', 'avatar': '👷‍♂️'}
}

# Simulate real-time data updates
def update_sensor_data():
    global sensor_data
    while True:
        # Simulate realistic variations
        sensor_data['temperature'] += random.uniform(-5, 5)
        sensor_data['pressure'] += random.uniform(-0.1, 0.1)
        sensor_data['energy_usage'] += random.uniform(-20, 20)
        sensor_data['kiln_speed'] += random.uniform(-0.05, 0.05)
        sensor_data['material_flow'] += random.uniform(-2, 2)
        sensor_data['vibration'] += random.uniform(-0.1, 0.1)
        sensor_data['humidity'] += random.uniform(-2, 2)
        sensor_data['co2_emissions'] += random.uniform(-0.05, 0.05)
        
        # Keep values within realistic ranges
        sensor_data['temperature'] = max(800, min(900, sensor_data['temperature']))
        sensor_data['pressure'] = max(2.0, min(3.0, sensor_data['pressure']))
        sensor_data['energy_usage'] = max(1000, min(1400, sensor_data['energy_usage']))
        sensor_data['kiln_speed'] = max(1.0, min(1.5, sensor_data['kiln_speed']))
        sensor_data['material_flow'] = max(40, min(50, sensor_data['material_flow']))
        sensor_data['vibration'] = max(0.5, min(1.2, sensor_data['vibration']))
        sensor_data['humidity'] = max(30, min(40, sensor_data['humidity']))
        sensor_data['co2_emissions'] = max(0.6, min(1.0, sensor_data['co2_emissions']))
        
        time.sleep(2)  # Update every 2 seconds

# Start background thread for data updates
data_thread = threading.Thread(target=update_sensor_data, daemon=True)
data_thread.start()

# Authentication decorator
def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in users and users[username]['password'] == password:
            session['user'] = username
            session['user_info'] = users[username]
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=session.get('user_info'))

@app.route('/energy')
@login_required
def energy():
    return render_template('energy.html', user=session.get('user_info'))

@app.route('/maintenance')
@login_required
def maintenance():
    return render_template('maintenance.html', user=session.get('user_info'))

@app.route('/waste')
@login_required
def waste():
    return render_template('waste.html', user=session.get('user_info'))

@app.route('/analytics')
@login_required
def analytics():
    return render_template('analytics.html', user=session.get('user_info'))

@app.route('/chat')
@login_required
def chat():
    return render_template('chat.html', user=session.get('user_info'))

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        try:
            # Get form data
            first_name = request.form.get('firstName', '').strip()
            last_name = request.form.get('lastName', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            company = request.form.get('company', '').strip()
            subject = request.form.get('subject', '').strip()
            message = request.form.get('message', '').strip()
            
            # Basic validation
            if not first_name or not last_name or not email or not subject or not message:
                return render_template('contact.html', 
                                     error_message="Please fill in all required fields.",
                                     form_data=request.form)
            
            # Email validation
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                return render_template('contact.html', 
                                     error_message="Please enter a valid email address.",
                                     form_data=request.form)
            
            # In a real application, you would save this to a database or send an email
            # For now, we'll just return a success message
            success_message = f"Thank you {first_name}! Your message has been received. We will get back to you within 24 hours at {email}."
            
            return render_template('contact.html', 
                                 success_message=success_message,
                                 form_data={
                                     'firstName': first_name,
                                     'lastName': last_name,
                                     'email': email,
                                     'phone': phone,
                                     'company': company,
                                     'subject': subject,
                                     'message': message
                                 })
        
        except Exception as e:
            return render_template('contact.html', 
                                 error_message="An error occurred while processing your request. Please try again.",
                                 form_data=request.form)
    
    return render_template('contact.html')

# API Routes
@app.route('/api/sensor-data')
def get_sensor_data():
    """Get real-time sensor data"""
    return jsonify({
        'data': sensor_data,
        'timestamp': datetime.now().isoformat(),
        'status': 'operational'
    })

@app.route('/api/energy-optimization', methods=['POST'])
def energy_optimization():
    """Energy optimization recommendations"""
    data = request.json
    current_energy = data.get('energy_usage', sensor_data['energy_usage'])
    
    # Advanced ML-based optimization simulation
    if current_energy > 1300:
        recommendation = "🚨 High energy consumption detected! Consider reducing kiln speed by 15% and optimizing temperature control. Immediate action required."
        savings_potential = 18
        priority = "high"
    elif current_energy > 1200:
        recommendation = "⚠️ Moderate energy usage detected. Fine-tune process parameters for 8-12% efficiency gain. Schedule optimization review."
        savings_potential = 10
        priority = "medium"
    else:
        recommendation = "✅ Energy usage is optimal. Maintain current parameters. Continue monitoring for peak efficiency."
        savings_potential = 3
        priority = "low"
    
    return jsonify({
        'recommendation': recommendation,
        'savings_potential': savings_potential,
        'priority': priority,
        'optimized_params': {
            'kiln_speed': sensor_data['kiln_speed'] * 0.95,
            'temperature': sensor_data['temperature'] - 10,
            'pressure': sensor_data['pressure'] * 0.98
        },
        'estimated_savings': round(savings_potential * current_energy / 100, 2)
    })

@app.route('/api/predictive-maintenance')
def predictive_maintenance():
    """Predictive maintenance analysis"""
    alerts = []
    
    if sensor_data['vibration'] > 1.0:
        alerts.append({
            'id': 'alert_001',
            'equipment': 'Kiln Motor',
            'severity': 'High',
            'message': 'High vibration detected. Schedule maintenance within 24 hours.',
            'confidence': 0.85,
            'timestamp': datetime.now().isoformat(),
            'location': 'Kiln Area A',
            'estimated_cost': 2500
        })
    
    if sensor_data['temperature'] > 880:
        alerts.append({
            'id': 'alert_002',
            'equipment': 'Kiln Lining',
            'severity': 'Medium',
            'message': 'Temperature approaching critical levels. Monitor closely.',
            'confidence': 0.72,
            'timestamp': datetime.now().isoformat(),
            'location': 'Kiln Area B',
            'estimated_cost': 1500
        })
    
    if sensor_data['pressure'] > 2.8:
        alerts.append({
            'id': 'alert_003',
            'equipment': 'Pressure System',
            'severity': 'Medium',
            'message': 'Pressure levels elevated. Check for blockages.',
            'confidence': 0.68,
            'timestamp': datetime.now().isoformat(),
            'location': 'Pressure Zone 1',
            'estimated_cost': 800
        })
    
    return jsonify({
        'alerts': alerts,
        'maintenance_score': 85,
        'next_inspection': (datetime.now() + timedelta(days=7)).isoformat(),
        'total_alerts': len(alerts),
        'critical_alerts': len([a for a in alerts if a['severity'] == 'High'])
    })

@app.route('/api/waste-detection', methods=['POST'])
def waste_detection():
    """Waste detection and classification"""
    waste_types = ['Concrete', 'Metal', 'Plastic', 'Organic', 'Glass', 'Rubber', 'Wood']
    detected_waste = random.sample(waste_types, random.randint(2, 4))
    
    recommendations = {
        'Concrete': 'Crush and reuse as aggregate material for new construction',
        'Metal': 'Send to metal recycling facility for processing',
        'Plastic': 'Process for energy recovery or recycling',
        'Organic': 'Compost for soil amendment and landscaping',
        'Glass': 'Melt down for new glass products',
        'Rubber': 'Process for rubber mulch or playground surfaces',
        'Wood': 'Convert to biomass fuel or wood chips'
    }
    
    waste_analysis = []
    total_savings = 0
    
    for waste in detected_waste:
        quantity = random.uniform(10, 100)
        reuse_potential = random.uniform(0.6, 0.95)
        cost_savings = random.uniform(50, 200)
        total_savings += cost_savings
        
        waste_analysis.append({
            'type': waste,
            'quantity': round(quantity, 1),
            'reuse_potential': round(reuse_potential, 2),
            'recommendation': recommendations[waste],
            'cost_savings': round(cost_savings, 2),
            'environmental_impact': round(reuse_potential * 100, 1)
        })
    
    return jsonify({
        'detected_waste': waste_analysis,
        'total_reuse_potential': round(sum(w['reuse_potential'] for w in waste_analysis) / len(waste_analysis), 2),
        'estimated_savings': round(total_savings, 2),
        'environmental_score': round(sum(w['environmental_impact'] for w in waste_analysis) / len(waste_analysis), 1)
    })

@app.route('/api/chat', methods=['POST'])
def chat_interface():
    """Advanced conversational AI interface"""
    query = request.json.get('query', '').lower()
    user_role = session.get('user_info', {}).get('role', 'operator')
    
    # Role-based responses
    if user_role == 'admin':
        responses = {
            'energy': f"📊 Current energy usage is {sensor_data['energy_usage']:.1f} kWh. Optimization recommendations available. As an admin, you can access detailed analytics.",
            'temperature': f"🌡️ Kiln temperature is {sensor_data['temperature']:.1f}°C. Within normal operating range. Full temperature logs available in analytics.",
            'maintenance': "🔧 Maintenance score: 85/100. 2 alerts require attention. Next inspection scheduled in 7 days. Would you like to schedule additional inspections?",
            'waste': "♻️ Waste detection system active. 3 material types identified for recycling. Potential savings: $150/day. Full waste analytics available.",
            'status': f"✅ Plant status: Operational. All systems running within parameters. Energy efficiency: 87%. Ready for your next command.",
            'help': "🤖 I can help with energy optimization, maintenance alerts, waste management, and operational status. What would you like to know?"
        }
    else:
        responses = {
            'energy': f"Current energy usage is {sensor_data['energy_usage']:.1f} kWh. Optimization recommendations available.",
            'temperature': f"Kiln temperature is {sensor_data['temperature']:.1f}°C. Within normal operating range.",
            'maintenance': "Maintenance score: 85/100. 2 alerts require attention. Next inspection scheduled in 7 days.",
            'waste': "Waste detection system active. 3 material types identified for recycling. Potential savings: $150/day.",
            'status': f"Plant status: Operational. All systems running within parameters. Energy efficiency: 87%.",
            'help': "I can help with energy optimization, maintenance alerts, waste management, and operational status. What would you like to know?"
        }
    
    # Find best matching response
    response = "I'm not sure how to help with that. Try asking about energy, temperature, maintenance, waste, or status."
    for key, value in responses.items():
        if key in query:
            response = value
            break
    
    return jsonify({
        'response': response,
        'timestamp': datetime.now().isoformat(),
        'user_role': user_role
    })

@app.route('/api/kpis')
def get_kpis():
    """Get comprehensive key performance indicators"""
    return jsonify({
        'energy_efficiency': 87,
        'uptime': 98.5,
        'maintenance_score': 85,
        'waste_reduction': 23,
        'co2_reduction': 15,
        'cost_savings': 12500,
        'safety_score': 94,
        'productivity': 91,
        'quality_score': 88,
        'sustainability_index': 82
    })


@app.route('/api/analytics')
def get_analytics():
    """Get detailed analytics data"""
    # Generate historical data for charts
    dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(30, 0, -1)]
    
    return jsonify({
        'energy_trend': [random.uniform(1000, 1400) for _ in range(30)],
        'temperature_trend': [random.uniform(800, 900) for _ in range(30)],
        'maintenance_costs': [random.uniform(5000, 15000) for _ in range(30)],
        'waste_processed': [random.uniform(50, 200) for _ in range(30)],
        'dates': dates,
        'efficiency_metrics': {
            'overall': 87,
            'energy': 89,
            'maintenance': 85,
            'waste': 82,
            'safety': 94
        }
    })

# Advanced API Endpoints
@app.route('/api/notifications')
def get_notifications():
    """Get system notifications and alerts"""
    notifications = [
        {
            "id": 1,
            "type": "warning",
            "title": "High Temperature Alert",
            "message": f"Kiln temperature reached {sensor_data['temperature']:.1f}°C",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "priority": "high"
        },
        {
            "id": 2,
            "type": "info",
            "title": "Maintenance Scheduled",
            "message": "Conveyor belt maintenance scheduled for tomorrow",
            "timestamp": (datetime.now() + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
            "priority": "medium"
        },
        {
            "id": 3,
            "type": "success",
            "title": "Energy Optimization Complete",
            "message": "Latest optimization cycle completed successfully",
            "timestamp": (datetime.now() - timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M:%S"),
            "priority": "low"
        }
    ]
    return jsonify(notifications)

@app.route('/api/performance-metrics')
def get_performance_metrics():
    """Get detailed performance metrics"""
    metrics = {
        "efficiency": {
            "current": 87.5,
            "target": 90.0,
            "trend": "increasing",
            "change": 2.3
        },
        "energy": {
            "current": sensor_data['energy_usage'],
            "target": 1100,
            "trend": "decreasing",
            "change": -5.2
        },
        "quality": {
            "current": 94.2,
            "target": 95.0,
            "trend": "stable",
            "change": 0.1
        },
        "safety": {
            "current": 98.7,
            "target": 99.0,
            "trend": "increasing",
            "change": 1.2
        }
    }
    return jsonify(metrics)

@app.route('/api/predictions')
def get_predictions():
    """Get AI predictions and forecasts"""
    predictions = {
        "energy_forecast": {
            "next_hour": round(sensor_data['energy_usage'] + random.uniform(-50, 50), 2),
            "next_day": round(sensor_data['energy_usage'] + random.uniform(-100, 100), 2),
            "next_week": round(sensor_data['energy_usage'] + random.uniform(-200, 200), 2)
        },
        "maintenance_forecast": {
            "next_failure": "Kiln Motor - 15 days",
            "risk_level": "Medium",
            "recommended_action": "Schedule preventive maintenance"
        },
        "production_forecast": {
            "daily_target": 1000,
            "predicted_output": 985,
            "confidence": 87.5
        }
    }
    return jsonify(predictions)

@app.route('/api/optimization-suggestions')
def get_optimization_suggestions():
    """Get AI-powered optimization suggestions"""
    suggestions = [
        {
            "id": 1,
            "category": "Energy",
            "title": "Optimize Kiln Temperature",
            "description": "Reduce kiln temperature by 5°C to save 15% energy",
            "impact": "High",
            "effort": "Low",
            "savings": "$2,500/month"
        },
        {
            "id": 2,
            "category": "Maintenance",
            "title": "Replace Conveyor Belt",
            "description": "Replace aging conveyor belt to prevent downtime",
            "impact": "Medium",
            "effort": "Medium",
            "savings": "Prevent $50,000 downtime"
        },
        {
            "id": 3,
            "category": "Quality",
            "title": "Adjust Material Flow",
            "description": "Increase material flow by 2% to improve quality",
            "impact": "High",
            "effort": "Low",
            "savings": "Improve quality score by 3%"
        }
    ]
    return jsonify(suggestions)

@app.route('/api/real-time-alerts')
def get_real_time_alerts():
    """Get real-time system alerts"""
    alerts = []
    
    # Temperature alert
    if sensor_data['temperature'] > 880:
        alerts.append({
            "id": "temp_high",
            "type": "critical",
            "message": f"High temperature detected: {sensor_data['temperature']:.1f}°C",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    # Vibration alert
    if sensor_data['vibration'] > 1.0:
        alerts.append({
            "id": "vibration_high",
            "type": "warning",
            "message": f"High vibration detected: {sensor_data['vibration']:.2f}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    # Energy usage alert
    if sensor_data['energy_usage'] > 1300:
        alerts.append({
            "id": "energy_high",
            "type": "warning",
            "message": f"High energy consumption: {sensor_data['energy_usage']:.1f} kWh",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return jsonify(alerts)

@app.route('/api/export-data')
def export_data():
    """Export system data for analysis"""
    export_data = {
        "timestamp": datetime.now().isoformat(),
        "sensor_data": sensor_data,
        "kpis": kpis,
        "exported_by": session.get('username', 'anonymous')
    }
    return jsonify(export_data)

@app.route('/api/contact-form', methods=['POST'])
def contact_form_api():
    """API endpoint for contact form submission"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['firstName', 'lastName', 'email', 'subject', 'message']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'{field} is required'
                }), 400
        
        # Email validation
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, data['email']):
            return jsonify({
                'success': False,
                'message': 'Invalid email address'
            }), 400
        
        # In a real application, save to database or send email
        # For now, just return success
        return jsonify({
            'success': True,
            'message': f"Thank you {data['firstName']}! Your message has been received.",
            'submission_id': f"CF{datetime.now().strftime('%Y%m%d%H%M%S')}"
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An error occurred while processing your request'
        }), 500

if __name__ == '__main__':
    print("🏭 Starting Premium AI Cement Plant Optimizer...")
    print("🌐 Complete website available at: http://localhost:5000")
    print("🔐 Login with: admin/admin123, engineer/engineer123, operator/operator123")
    print("🛑 Press Ctrl+C to stop the application")
    print("-" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
