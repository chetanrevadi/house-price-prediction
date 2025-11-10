import csv
import json
import os
from datetime import datetime
from typing import Dict, Any, List
import pandas as pd

LOG_FILE = 'monitoring.csv'
BASELINE_FILE = 'monitor_baseline.json'

class Monitor:
    def __init__(self, log_file: str = LOG_FILE, baseline_file: str = BASELINE_FILE):
        self.log_file = log_file
        self.baseline_file = baseline_file
        # ensure CSV header exists
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'input_json', 'prediction', 'model_version'])
    
    def log_prediction(self, input_data: Dict[str, Any], prediction: float, model_version: str = None):
        row = [
            datetime.utcnow().isoformat(),
            json.dumps(input_data, ensure_ascii=False),
            float(prediction),
            model_version if model_version is not None else ''
        ]
        with open(self.log_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)
    
    def load_logs(self) -> pd.DataFrame:
        if not os.path.exists(self.log_file):
            return pd.DataFrame(columns=['timestamp', 'input_json', 'prediction', 'model_version'])
        df = pd.read_csv(self.log_file)
        # parse input_json into dict columns when possible
        try:
            inputs = df['input_json'].apply(lambda s: json.loads(s))
            inputs_df = pd.json_normalize(inputs)
            df = pd.concat([df.drop(columns=['input_json']), inputs_df], axis=1)
        except Exception:
            pass
        return df
    
    def get_stats(self) -> Dict[str, Any]:
        df = self.load_logs()
        if df.empty:
            return {'count': 0}
        stats = {
            'count': int(len(df)),
            'prediction_mean': float(df['prediction'].mean()),
            'prediction_min': float(df['prediction'].min()),
            'prediction_max': float(df['prediction'].max())
        }
        return stats
    
    def get_recent_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        df = self.load_logs()
        if df.empty:
            return []
        recent = df.tail(limit).to_dict(orient='records')
        # convert numpy types
        return json.loads(json.dumps(recent, default=str))
    
    def load_baseline(self) -> Dict[str, Any]:
        if not os.path.exists(self.baseline_file):
            return {}
        with open(self.baseline_file, 'r') as f:
            return json.load(f)
    
    def detect_drift(self, window: int = 100, z_threshold: float = 3.0) -> Dict[str, Any]:
        baseline = self.load_baseline()
        if not baseline:
            return {'status': 'no_baseline'}
        df = self.load_logs()
        if df.empty:
            return {'status': 'no_logs'}
        numeric_cols = baseline.get('numeric_columns', [])
        if not numeric_cols:
            return {'status': 'no_numeric_baseline'}
        recent = df.tail(window)
        alerts = []
        for col in numeric_cols:
            if col not in recent.columns:
                continue
            try:
                recent_mean = float(recent[col].astype(float).mean())
                base_mean = baseline['describe']['mean'].get(col)
                base_std = baseline['describe']['std'].get(col)
                if base_mean is None or base_std is None or base_std == 0:
                    continue
                z = abs(recent_mean - base_mean) / base_std
                if z > z_threshold:
                    alerts.append({
                        'feature': col,
                        'baseline_mean': base_mean,
                        'baseline_std': base_std,
                        'recent_mean': recent_mean,
                        'z_score': z
                    })
            except Exception:
                continue
        return {'alerts': alerts, 'checked_features': len(numeric_cols)}