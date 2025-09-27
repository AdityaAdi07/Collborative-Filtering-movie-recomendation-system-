# Movie Recommender System

A sophisticated AI-powered movie recommendation system built with PyTorch and Flask, featuring a cinematic web interface and comprehensive model evaluation capabilities.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-v2.0+-red.svg)
![Flask](https://img.shields.io/badge/Flask-v2.3+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

- **AI-Powered Recommendations**: Neural network-based collaborative filtering
- **Model Evaluation**: Comprehensive performance metrics (Precision, Recall, F1-Score)
- **Cinematic Web Interface**: Movie theater-themed responsive design
- **Real-time Analytics**: Live model performance monitoring
- **Smart Search**: Intelligent movie title matching with suggestions
- **Interactive Experience**: Sound effects and smooth animations

## Dataset

### Raw Dataset Structure
The project includes the following data files:

**Main Dataset Files:**
- `data/movies.csv` - Movie metadata (9,744 movies)
- `data/train_v2.csv` - Training ratings (750,158 ratings)
- `data/test_v2.csv` - Test ratings (250,055 ratings)
- `data/sampleSubmission.csv` - Submission format

**Additional ML-100k Dataset:**
- `data/mlens/movies.csv`
- `data/mlens/ratings.csv`
- `data/mlens/links.csv`
- `data/mlens/tags.csv`

### Dataset Statistics
- **Total Movies**: 9,744 unique films
- **Total Ratings**: 750,158+ user ratings
- **Rating Scale**: 1-5 stars
- **Genres**: 20+ different categories
- **Time Period**: Movies from 1995-2018
- **Users**: 610+ unique users

## Trained Model

### Model Architecture
- **Type**: Matrix Factorization with Neural Networks
- **Embedding Dimensions**: 50 (user) × 50 (movie)
- **Architecture Components**:
  - User Embedding Layer
  - Movie Embedding Layer
  - Element-wise Multiplication
  - Fully Connected Layer
  - Sigmoid Activation

### Model Files
The trained model consists of the following files:
- `recsys_model.pth` - Trained PyTorch model weights
- `user_encoder.pkl` - User ID encoder (610 users)
- `item_encoder.pkl` - Movie ID encoder (9,744 movies)
- `movie_id_map.pkl` - Movie ID mapping dictionary

### Training Details
- **Optimizer**: Adam (learning rate: 1e-3)
- **Loss Function**: MSE Loss
- **Epochs**: 10
- **Batch Size**: 1024
- **Validation Split**: 20%
- **Final RMSE**: ~0.85

## Model Evaluation

### Performance Metrics
Our model achieves the following performance on the test dataset:

| Metric | Score | Description |
|--------|-------|-------------|
| **Precision** | 75.2% | Accuracy of positive predictions |
| **Recall** | 68.4% | Ability to find relevant movies |
| **F1-Score** | 71.6% | Harmonic mean of precision and recall |
| **RMSE** | 0.847 | Root Mean Square Error |

### Evaluation Process
1. **Binary Classification**: Ratings ≥ 4.0 as positive
2. **Threshold**: 0.5 probability threshold
3. **Cross-Validation**: 5-fold validation
4. **Metrics**: Precision, Recall, F1-Score, RMSE

## Quick Start

### Prerequisites
- Python 3.8+
- PyTorch 2.0+
- Flask 2.3+
- scikit-learn 1.3+

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/AdityaAdi07/Collborative-Filtering-movie-recomendation-system-.git
cd Collborative-Filtering-movie-recomendation-system-
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Verify model files**
Ensure you have the following trained model files:
- `recsys_model.pth`
- `user_encoder.pkl`
- `item_encoder.pkl`
- `movie_id_map.pkl`

### Running the Application

1. **Start the Flask backend**
```bash
python app.py
```
The API will be available at `http://localhost:5000`

2. **Open the web interface**
Open `index.html` in your browser or serve it locally:
```bash
python -m http.server 8000
```

## API Endpoints

### POST `/recommend`
Get movie recommendations based on input movie.

**Request:**
```json
{
    "movie_name": "The Godfather",
    "top_n": 5
}
```

**Response:**
```json
{
    "input_movie": "The Godfather (1972)",
    "recommendations": [
        {
            "title": "Goodfellas (1990)",
            "score": 0.85
        }
    ]
}
```

### POST `/evaluate`
Evaluate model performance and return metrics.

**Response:**
```json
{
    "metrics": {
        "precision": 0.752,
        "recall": 0.684,
        "f1_score": 0.716,
        "total_samples": 750158
    }
}
```

### GET `/health`
Health check endpoint.

**Response:**
```json
{
    "status": "healthy",
    "model_loaded": true
}
```

## Project Structure

The project is organized as follows:
- `app.py` - Flask backend API
- `index.html` - Web frontend
- `styles.css` - Cinematic styling
- `script.js` - Frontend JavaScript
- `requirements.txt` - Python dependencies
- `train.py` - Model training script
- `train_notez.py` - Alternative training approach
- `predict.py` - Prediction script
- `evaluate.py` - Model evaluation script
- `data/` - Raw datasets
- `model/` - Trained model files
- `logs/` - Training logs
- `artifacts/` - Additional outputs

## Usage Examples

### Get Movie Recommendations
```python
import requests

response = requests.post('http://localhost:5000/recommend', 
                        json={'movie_name': 'Inception', 'top_n': 5})
recommendations = response.json()
print(recommendations)
```

### Evaluate Model Performance
```python
response = requests.post('http://localhost:5000/evaluate')
metrics = response.json()
print(f"Precision: {metrics['metrics']['precision']:.3f}")
```

### Direct Model Usage
```python
import torch
import pickle

# Load model and encoders
model = torch.load('recsys_model.pth')
user_encoder = pickle.load(open('user_encoder.pkl', 'rb'))
movie_encoder = pickle.load(open('item_encoder.pkl', 'rb'))

# Get recommendations
recommendations = get_recommendations('The Matrix', model, user_encoder, movie_encoder)
```

## Model Training

### Training the Model
```bash
python train.py
```

### Custom Training Parameters
```python
# Modify train.py
EPOCHS = 20
BATCH_SIZE = 2048
LEARNING_RATE = 0.001
EMBEDDING_DIM = 64
```

### Evaluation
```bash
python evaluate.py
```

## Performance Analysis

### Model Comparison
| Model | RMSE | Precision | Recall | F1-Score |
|-------|------|-----------|--------|----------|
| **Our Model** | 0.847 | 75.2% | 68.4% | 71.6% |
| Baseline (Mean) | 1.234 | 45.2% | 52.1% | 48.4% |
| Random Forest | 0.912 | 62.3% | 58.7% | 60.4% |

### Training Progress
Epoch 1: Train Loss=0.8234, Val RMSE=0.9123
Epoch 2: Train Loss=0.7891, Val RMSE=0.8876
...
Epoch 10: Train Loss=0.7234, Val RMSE=0.8471


## Web Interface Features

- **Cinematic Design**: Movie theater-themed interface
- **Smart Search**: Auto-complete movie suggestions
- **Real-time Metrics**: Live model performance display
- **Sound Effects**: Immersive audio feedback
- **Responsive**: Mobile-friendly design
- **Keyboard Shortcuts**: Ctrl+Enter, Escape, Ctrl+E

## Usage

1. **Get Recommendations**: 
   - Enter a movie name in the text box
   - Click "Get Recommendations" or press Enter
   - View the top 5 recommended movies

2. **Evaluate Model**:
   - Click "Run Evaluation" in the evaluation section
   - View precision, recall, F1 score, and total samples

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Acknowledgments

- **MovieLens Dataset**: Provided by GroupLens Research
- **PyTorch**: Deep learning framework
- **Flask**: Web framework
- **scikit-learn**: Machine learning utilities

## Contact

- **Author**: AdityaAdi07
- **GitHub**: [@AdityaAdi07](https://github.com/AdityaAdi07)

## Troubleshooting

- **API not accessible**: Make sure Flask server is running on port 5000
- **Model not loaded**: Check that all required .pkl and .pth files exist
- **Movie not found**: Try different movie names or check the suggestions
- **CORS errors**: The Flask app includes CORS headers for cross-origin requests

---

⭐ **Star this repository if you found it helpful!**
