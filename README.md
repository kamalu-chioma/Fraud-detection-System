# Credit Card Fraud Detection System

An **autoencoder-based anomaly detection system** for detecting fraudulent credit card transactions with an interactive web interface and deployment-ready Flask application.

Using unsupervised deep learning, the model learns to reconstruct normal transaction patterns and flags deviations as anomalies.

---

## Features

- 🔍 **Interactive Web UI** - Beautiful, modern interface for real-time fraud detection
- 📊 **Batch Processing** - Upload CSV files for bulk transaction analysis
- 🎯 **Single Transaction** - Quick fraud checks for individual transactions
- 📈 **Confidence Scores** - Anomaly scores and confidence metrics
- 🚀 **Deployment Ready** - Pre-configured for Vercel deployment
- 🔧 **CLI Tools** - Command-line scripts for training and evaluation

---

## Project Overview

- Dataset: [Credit Card Fraud Detection (Kaggle)](https://www.kaggle.com/mlg-ulb/creditcardfraud)  
- Model: Fully connected Autoencoder  
- Training: On normal (non-fraud) transactions only  
- Evaluation: Reconstruction error thresholding for anomaly detection
- Threshold tuning using F1 score maximization
- Confidence scoring for anomaly predictions
- Tested on CPU-friendly environments (no CUDA required)

---

## Project Structure

```
fraud-detection/
├── app.py                    # Flask web application
├── api/                      # Vercel serverless functions
│   └── index.py
├── templates/                # HTML templates
│   └── index.html
├── data/                     # Model files and sample data
│   ├── autoencoder_model.pth
│   └── best_threshold.pkl
├── src/                      # Core source code
│   ├── models/
│   │   └── autoencoder.py
│   ├── data/
│   │   └── dataloader.py
│   ├── train.py
│   ├── evaluate.py
│   └── predict.py
├── scripts/                  # CLI scripts
│   ├── train_model.py
│   ├── evaluate_model.py
│   └── model_predict.py
├── notebooks/                # Development notebooks
├── requirements.txt          # Python dependencies
├── vercel.json              # Vercel configuration
└── README.md
```

---

## Quick Start

### Option 1: Web Application (Recommended)

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the Flask app:**
```bash
python app.py
```

3. **Open your browser:**
Navigate to `http://localhost:5000`

### Option 2: CLI Tools

1. **Set up environment:**
```bash
conda env create -f environment.yml
conda activate fraud-detection
```

2. **Train Model:**
```bash
python scripts/train_model.py
```

3. **Evaluate and Find Threshold:**
```bash
python scripts/evaluate_model.py
```

4. **Predict on New Data:**
```bash
python scripts/model_predict.py \
  --input_path data/new_samples.csv \
  --model_path data/autoencoder_model.pth \
  --threshold_path data/best_threshold.pkl \
  --output_path results/predictions.csv
```

---

## Deployment to Vercel

### Prerequisites
- Vercel account
- Model files (`data/autoencoder_model.pth` and `data/best_threshold.pkl`) in your repository

### Deployment Steps

1. **Install Vercel CLI:**
```bash
npm i -g vercel
```

2. **Deploy:**
```bash
vercel
```

3. **For production:**
```bash
vercel --prod
```

### Important Notes for Vercel

- **Model Files**: Ensure `data/autoencoder_model.pth` and `data/best_threshold.pkl` are committed to your repository (they should be since they're model artifacts)
- **Build Time**: Initial deployment may take longer due to PyTorch installation
- **Function Size**: Vercel has a 50MB limit per function; PyTorch CPU-only version is ~150MB, so you may need to:
  - Use PyTorch's CPU-only build: `torch==2.1.0+cpu` (modify requirements.txt)
  - Or consider using a lighter model for production

### Alternative: Use PyTorch CPU-only (Smaller)

If deployment size is an issue, update `requirements.txt`:
```txt
--extra-index-url https://download.pytorch.org/whl/cpu
torch==2.1.0+cpu
```

---

## API Endpoints

### POST `/predict`
Predict fraud for transaction(s).

**Request Body (Single Transaction):**
```json
{
  "features": [0.496, -0.138, 0.647, ...]  // 30 features
}
```

**Request Body (Batch CSV):**
```json
{
  "csv_data": "feature_0,feature_1,...,feature_29\n0.496,-0.138,...\n..."
}
```

**Response:**
```json
{
  "success": true,
  "threshold": 0.36308,
  "predictions": [
    {
      "sample_id": 1,
      "anomaly_score": 0.123456,
      "confidence_score": 0.85,
      "is_anomaly": false,
      "status": "Normal"
    }
  ],
  "summary": {
    "total_samples": 1,
    "anomalies_detected": 0,
    "normal_transactions": 1
  }
}
```

### GET `/health`
Health check endpoint.

---

## Development

### Training a New Model

1. Place your training data in the expected format
2. Update `scripts/train_model.py` if needed
3. Run training:
```bash
python scripts/train_model.py --epochs 50 --batch_size 128
```

### Evaluating Model Performance

```bash
python scripts/evaluate_model.py \
  --model_path data/autoencoder_model.pth \
  --threshold_path data/best_threshold.txt \
  --data_dir data/splits.pkl
```

---

## Troubleshooting

### Model Not Loading
- Ensure `data/autoencoder_model.pth` exists
- Check that the model was trained with the same input dimensions (30 features)

### Threshold Format Error
- The app supports both `.pkl` and `.txt` threshold files
- Ensure at least one threshold file exists in the `data/` directory

### Vercel Deployment Issues
- Check build logs for dependency installation errors
- Ensure model files are committed (not in .gitignore)
- Consider using PyTorch CPU-only version for smaller deployment size

---

## License

This project is for educational purposes.

---

## Acknowledgments

- Dataset: [Credit Card Fraud Detection (Kaggle)](https://www.kaggle.com/mlg-ulb/creditcardfraud)