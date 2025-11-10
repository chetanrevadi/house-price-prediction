import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from model import HousePriceModel
from monitor import Monitor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

class AutoRetrainer:
    def __init__(self, 
                 data_path: str,
                 model_dir: str = 'models',
                 drift_threshold: float = 2.0,
                 min_samples: int = 2):  # Changed from 10 to 2
        self.data_path = data_path
        self.model_dir = model_dir
        self.drift_threshold = drift_threshold
        self.min_samples = min_samples
        self.monitor = Monitor()
        os.makedirs(model_dir, exist_ok=True)

    def check_drift(self) -> bool:
        """Check if model needs retraining based on drift"""
        drift_results = self.monitor.detect_drift(z_threshold=self.drift_threshold)
        return len(drift_results.get('alerts', [])) > 0

    def validate_model(self, model, X_test, y_test) -> dict:
        """Validate model performance"""
        y_pred = model.predict(X_test)
        return {
            'mae': mean_absolute_error(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'r2': r2_score(y_test, y_pred)
        }

    def retrain(self) -> bool:
        """Retrain model if needed"""
        try:
            # Check if we have enough new data
            logs_df = self.monitor.load_logs()
            if len(logs_df) < self.min_samples:
                print(f"Not enough samples ({len(logs_df)} < {self.min_samples})")
                return False

            # Check for drift
            if not self.check_drift():
                print("No significant drift detected")
                return False

            print("Retraining model...")
            
            # Load original training data
            data = pd.read_csv(self.data_path)
            
            # Train new model
            new_model = HousePriceModel()
            new_model.train(self.data_path)
            
            # Validate performance
            X = data.drop('median_house_value', axis=1)
            y = data['median_house_value']
            metrics = self.validate_model(new_model.model, X, y)
            
            # Save if validation passes
            if metrics['r2'] > 0.7:  # minimum R² threshold
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                model_path = os.path.join(self.model_dir, f'model_{timestamp}.joblib')
                new_model.save_model(model_path)
                
                # Update production model
                new_model.save_model('house_price_model.joblib')
                
                # Log retraining
                with open('retrain_history.json', 'a') as f:
                    log_entry = {
                        'timestamp': timestamp,
                        'metrics': metrics,
                        'model_path': model_path
                    }
                    f.write(json.dumps(log_entry) + '\n')
                
                print(f"Model retrained successfully. R² score: {metrics['r2']:.4f}")
                return True
            else:
                print(f"New model didn't meet performance threshold. R² score: {metrics['r2']:.4f}")
                return False
                
        except Exception as e:
            print(f"Retraining failed: {str(e)}")
            return False

if __name__ == '__main__':
    retrainer = AutoRetrainer(
        data_path=r"C:\Users\HP\Desktop\proj\housing.csv",
        drift_threshold=3.0,
        min_samples=50
    )
    retrainer.retrain()