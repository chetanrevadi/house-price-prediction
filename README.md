# House Price Prediction ML Project

This is a machine learning project for predicting house prices using various features. The project includes:

## Features

- **Flask Web Application**: User-friendly interface for making predictions
- **Machine Learning Model**: Random Forest model for price prediction
- **MLflow Tracking**: Experiment tracking and model versioning
- **Model Monitoring**: Performance monitoring and drift detection
- **Auto-retraining**: Automatic model retraining based on performance metrics
- **Docker Support**: Containerized deployment
- **Testing**: Comprehensive test suite

## Project Structure

- `app.py` - Flask web application
- `model.py` - Machine learning model training and prediction
- `monitor.py` - Model performance monitoring
- `auto_retrain.py` - Automatic retraining functionality
- `requirements.txt` - Python dependencies
- `Dockerfile` - Docker configuration
- `templates/` - HTML templates for the web interface
- `static/` - CSS and JavaScript files

## Getting Started

1. Install dependencies: `pip install -r requirements.txt`
2. Run the Flask app: `python app.py`
3. Open your browser and navigate to `http://localhost:5000`

## Model Performance

The model uses Random Forest algorithm and tracks various metrics including:

- Mean Absolute Error (MAE)
- Mean Squared Error (MSE)
- R² Score
- Root Mean Squared Error (RMSE)

## Monitoring and Retraining

The system automatically monitors model performance and triggers retraining when:

- Accuracy drops below 85%
- Data drift is detected
- New data threshold is reached
