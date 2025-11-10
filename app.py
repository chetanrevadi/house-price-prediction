from flask import Flask, request, jsonify, render_template
import pandas as pd
from model import HousePriceModel
import os
from datetime import datetime
from monitor import Monitor

app = Flask(__name__)

def get_latest_model():
    """Get the latest model file from models directory"""
    model_dir = 'models'
    if not os.path.exists(model_dir):
        return 'house_price_model.joblib'
    
    models = [f for f in os.listdir(model_dir) if f.startswith('model_')]
    if not models:
        return 'house_price_model.joblib'
    
    return os.path.join(model_dir, sorted(models)[-1])

# Load the trained model
model = HousePriceModel.load_model(get_latest_model())

# Monitoring utility
monitor = Monitor()

def _model_version():
    try:
        ts = os.path.getmtime('house_price_model.joblib')
        return f"house_price_model.joblib@{int(ts)}"
    except Exception:
        return "unknown"

@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Check if request has JSON data
        if not request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'Request must be JSON'
            }), 400

        # Get data from request
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['longitude', 'latitude', 'housing_median_age', 
                         'total_rooms', 'total_bedrooms', 'population',
                         'households', 'median_income', 'ocean_proximity']
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'status': 'error',
                'message': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Convert to DataFrame
        input_data = pd.DataFrame([data])
        
        # Make prediction
        prediction = model.predict(input_data)[0]
        
        # Log prediction for monitoring
        monitor.log_prediction(data, float(prediction), model_version=_model_version())
        
        return jsonify({
            'status': 'success',
            'predicted_price': float(prediction),
            'message': 'Prediction successful'
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# Monitoring endpoints
@app.route('/monitor/stats', methods=['GET'])
def monitor_stats():
    return jsonify(monitor.get_stats())

@app.route('/monitor/logs', methods=['GET'])
def monitor_logs():
    limit = int(request.args.get('limit', 100))
    return jsonify(monitor.get_recent_logs(limit=limit))

@app.route('/monitor/drift', methods=['GET'])
def monitor_drift():
    window = int(request.args.get('window', 100))
    z = float(request.args.get('z', 3.0))
    return jsonify(monitor.detect_drift(window=window, z_threshold=z))

if __name__ == '__main__':
    app.run(debug=True, port=5000)