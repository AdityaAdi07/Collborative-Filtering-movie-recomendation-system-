from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
import torch.nn as nn
import pandas as pd
import pickle
from difflib import get_close_matches
from sklearn.metrics import precision_score, recall_score, f1_score
from torch.utils.data import DataLoader, TensorDataset
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Global variables for model and data
model = None
movies_df = None
user_encoder = None
movie_encoder = None
movie_id_map = None

# Model class definition (same as in predict.py)
class MFModel(nn.Module):
    def __init__(self, num_users, num_movies, embedding_dim=50):
        super(MFModel, self).__init__()
        self.user_emb = nn.Embedding(num_users, embedding_dim)
        self.movie_emb = nn.Embedding(num_movies, embedding_dim)
        self.fc = nn.Linear(embedding_dim, 1)

    def forward(self, user, movie):
        u = self.user_emb(user)
        m = self.movie_emb(movie)
        x = u * m
        x = self.fc(x)
        return x.squeeze()

def load_model_and_data():
    """Load the trained model and required data files"""
    global model, movies_df, user_encoder, movie_encoder, movie_id_map
    
    try:
        # Load movies data
        movies_df = pd.read_csv("data/movies.csv")
        
        # Load encoders
        with open("user_encoder.pkl", "rb") as f:
            user_encoder = pickle.load(f)
        with open("item_encoder.pkl", "rb") as f:
            movie_encoder = pickle.load(f)
        with open("movie_id_map.pkl", "rb") as f:
            movie_id_map = pickle.load(f)
        
        # Initialize model
        num_users = len(user_encoder.classes_)
        num_movies = len(movie_encoder.classes_)
        model = MFModel(num_users, num_movies)
        model.load_state_dict(torch.load("recsys_model.pth", map_location="cpu"))
        model.eval()
        
        print("✅ Model and data loaded successfully")
        return True
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False

@app.route('/recommend', methods=['POST'])
def recommend():
    """Endpoint to get movie recommendations"""
    try:
        data = request.get_json()
        movie_name = data.get('movie_name', '').strip()
        top_n = data.get('top_n', 5)
        
        if not movie_name:
            return jsonify({'error': 'Movie name is required'}), 400
        
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Find movie matches
        all_titles = movies_df["title"].tolist()
        matches = get_close_matches(movie_name, all_titles, n=1, cutoff=0.5)
        
        if not matches:
            return jsonify({
                'error': f'Movie "{movie_name}" not found in dataset',
                'suggestions': all_titles[:10]  # Return first 10 movies as suggestions
            }), 404
        
        movie_title = matches[0]
        movie_row = movies_df[movies_df["title"] == movie_title].iloc[0]
        movie_id = movie_row["movieId"]
        
        # Check if movie is in training set
        if movie_id not in movie_id_map:
            return jsonify({
                'error': f'Movie "{movie_title}" not in training set',
                'suggestions': all_titles[:10]
            }), 404
        
        movie_idx = movie_id_map[movie_id]
        
        # Use a dummy user for recommendations (user_idx = 0)
        user_idx = 0
        
        # Predict scores for all movies
        movie_indices = torch.arange(len(movie_encoder.classes_))
        user_tensor = torch.tensor([user_idx] * len(movie_encoder.classes_))
        
        with torch.no_grad():
            scores = model(user_tensor, movie_indices).detach().numpy()
        
        # Sort and get top recommendations
        top_indices = scores.argsort()[::-1][:top_n+1]
        
        recommendations = []
        for idx in top_indices:
            rec_id = movie_encoder.inverse_transform([idx])[0]
            rec_title = movies_df[movies_df["movieId"] == rec_id]["title"].values[0]
            if rec_title != movie_title:  # Don't include the input movie
                recommendations.append({
                    'title': rec_title,
                    'score': float(scores[idx])
                })
        
        return jsonify({
            'input_movie': movie_title,
            'recommendations': recommendations[:top_n]
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/evaluate', methods=['POST'])
def evaluate():
    """Endpoint to evaluate the model and return metrics"""
    try:
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Load and prepare evaluation data
        ratings = pd.read_csv("data/train_v2.csv")
        
        # Filter to known movies
        known_movies = set(movie_encoder.classes_)
        ratings = ratings[ratings["movie"].isin(known_movies)]
        
        # Encode users and movies
        ratings["user"] = user_encoder.transform(ratings["user"])
        ratings["movie"] = movie_encoder.transform(ratings["movie"])
        
        X = torch.tensor(ratings[["user", "movie"]].values, dtype=torch.long)
        y = torch.tensor((ratings["rating"].values >= 4).astype(int), dtype=torch.float32)
        
        dataset = TensorDataset(X, y)
        dataloader = DataLoader(dataset, batch_size=64, shuffle=False)
        
        # Evaluate model
        y_true, y_pred = [], []
        
        with torch.no_grad():
            for xb, yb in dataloader:
                # For the MFModel, we need to handle the input differently
                user_tensor = xb[:, 0]
                movie_tensor = xb[:, 1]
                outputs = model(user_tensor, movie_tensor)
                preds = (outputs >= 0.5).int()
                y_true.extend(yb.tolist())
                y_pred.extend(preds.tolist())
        
        # Calculate metrics
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        
        return jsonify({
            'metrics': {
                'precision': float(precision),
                'recall': float(recall),
                'f1_score': float(f1),
                'total_samples': len(y_true)
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    })

if __name__ == '__main__':
    # Load model and data on startup
    if load_model_and_data():
        print("🚀 Starting Flask server...")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("❌ Failed to load model. Please check your files.")