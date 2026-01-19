import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify
from src.models.autoencoder import Autoencoder
import pickle

app = Flask(__name__)

# Global variables for model
model = None
threshold = None
input_dim = None

def load_model():
    """Load the trained model and threshold"""
    global model, threshold, input_dim
    
    # Get base directory (works for both local and Vercel)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    model_path = os.path.join(base_dir, 'data', 'autoencoder_model.pth')
    threshold_path_pkl = os.path.join(base_dir, 'data', 'best_threshold.pkl')
    threshold_path_txt = os.path.join(base_dir, 'data', 'best_threshold.txt')
    
    # Determine input dimension from model or assume 30 (credit card features)
    # Try to load a sample to determine dimensions
    sample_path = os.path.join(base_dir, 'data', 'new_samples.csv')
    if os.path.exists(sample_path):
        sample_df = pd.read_csv(sample_path, nrows=1)
        input_dim = sample_df.shape[1]
    else:
        input_dim = 30  # Default for credit card fraud detection
    
    # Load model
    if os.path.exists(model_path):
        model = Autoencoder(input_dim)
        model.load_state_dict(torch.load(model_path, weights_only=True, map_location='cpu'))
        model.eval()
    else:
        raise FileNotFoundError(f"Model not found at {model_path}")
    
    # Load threshold (support both formats)
    if os.path.exists(threshold_path_pkl):
        with open(threshold_path_pkl, 'rb') as f:
            threshold = pickle.load(f)
    elif os.path.exists(threshold_path_txt):
        with open(threshold_path_txt, 'r') as f:
            threshold = float(f.read().strip())
    else:
        threshold = 0.5  # Default threshold
    
    print(f"Model loaded successfully. Input dim: {input_dim}, Threshold: {threshold}")

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

def extract_numeric_features(df):
    """
    Automatically extract numeric features from DataFrame.
    Excludes common non-feature columns like IDs, timestamps, etc.
    """
    # Identify numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Exclude common non-feature columns (case-insensitive)
    exclude_keywords = ['id', 'index', 'timestamp', 'date', 'time', 'label', 'target', 
                       'class', 'is_fraud', 'fraud', 'is_anomaly', 'anomaly']
    
    feature_cols = []
    for col in numeric_cols:
        col_lower = col.lower()
        # Keep column if it doesn't match exclude keywords
        if not any(keyword in col_lower for keyword in exclude_keywords):
            feature_cols.append(col)
    
    # If no feature columns found after filtering, use all numeric columns
    if len(feature_cols) == 0:
        feature_cols = numeric_cols
    
    # Sort columns for consistency
    feature_cols.sort()
    
    return df[feature_cols].values, feature_cols

@app.route('/predict', methods=['POST'])
def predict():
    """Handle prediction requests"""
    try:
        data = request.get_json()
        
        if 'features' in data:
            # Single prediction
            features = np.array(data['features']).reshape(1, -1)
            feature_names = None
        elif 'csv_data' in data:
            # Batch prediction from CSV - automatically detect features
            import io
            csv_data = io.StringIO(data['csv_data'])
            df = pd.read_csv(csv_data)
            
            # Automatically extract numeric features
            features, feature_names = extract_numeric_features(df)
        else:
            return jsonify({'error': 'Invalid request. Provide "features" or "csv_data"'}), 400
        
        # Validate input dimensions
        if features.shape[1] != input_dim:
            return jsonify({
                'error': f'Invalid number of features. Expected {input_dim}, got {features.shape[1]}. ' +
                        f'{"Features detected: " + ", ".join(feature_names) if feature_names else ""}'
            }), 400
        
        # Convert to tensor
        X = torch.tensor(features, dtype=torch.float32)
        
        # Make predictions
        with torch.no_grad():
            outputs = model(X)
            mse = torch.mean((outputs - X) ** 2, dim=1)
            anomaly_scores = mse.numpy()
        
        # Normalize scores for confidence
        min_score = anomaly_scores.min()
        max_score = anomaly_scores.max()
        if max_score - min_score > 0:
            confidence_scores = (anomaly_scores - min_score) / (max_score - min_score)
        else:
            confidence_scores = np.zeros_like(anomaly_scores)
        
        # Predict labels
        predictions = (anomaly_scores > threshold).astype(int)
        
        # Format results
        results = []
        for i in range(len(predictions)):
            results.append({
                'sample_id': i + 1,
                'anomaly_score': float(anomaly_scores[i]),
                'confidence_score': float(confidence_scores[i]),
                'is_anomaly': bool(predictions[i]),
                'status': 'Fraudulent' if predictions[i] else 'Normal'
            })
        
        response = {
            'success': True,
            'threshold': float(threshold),
            'predictions': results,
            'summary': {
                'total_samples': len(predictions),
                'anomalies_detected': int(predictions.sum()),
                'normal_transactions': int((predictions == 0).sum())
            }
        }
        
        # Add feature names if available (for CSV uploads)
        if feature_names:
            response['features_used'] = feature_names
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'threshold': float(threshold) if threshold is not None else None,
        'input_dim': input_dim
    })

# Load model when app starts
try:
    load_model()
except Exception as e:
    print(f"Warning: Could not load model: {e}")
    print("App will start but predictions will fail until model is available")

# For Vercel deployment
try:
    from serverless_http import serverless
    handler = serverless(app)
except ImportError:
    handler = None

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

