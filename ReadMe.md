# Movie Recommender Web Application

A web-based frontend for the movie recommender system with Flask backend API.

## Features

- **Movie Recommendations**: Enter a movie name and get personalized recommendations
- **Model Evaluation**: Run evaluation metrics (Precision, Recall, F1 Score) on the trained model
- **Modern UI**: Clean, responsive design with loading states and error handling

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Ensure Model Files Exist

Make sure you have the following files in your project directory:
- `recsys_model.pth` (trained model)
- `user_encoder.pkl` (user encoder)
- `item_encoder.pkl` (movie encoder)
- `movie_id_map.pkl` (movie ID mapping)
- `data/movies.csv` (movie data)
- `data/train_v2.csv` (training data)

### 3. Start the Flask Backend

```bash
python app.py
```

The API will be available at `http://localhost:5000`

### 4. Open the Frontend

Open `index.html` in your web browser or serve it using a local server:

```bash
# Using Python's built-in server
python -m http.server 8000
```

Then visit `http://localhost:8000`

## API Endpoints

### POST `/recommend`
Get movie recommendations based on input movie.

**Request:**
```json
{
    "movie_name": "Toy Story",
    "top_n": 5
}
```

**Response:**
```json
{
    "input_movie": "Toy Story (1995)",
    "recommendations": [
        {
            "title": "Movie Title",
            "score": 0.85
        }
    ]
}
```

### POST `/evaluate`
Evaluate the model and return performance metrics.

**Response:**
```json
{
    "metrics": {
        "precision": 0.75,
        "recall": 0.68,
        "f1_score": 0.71,
        "total_samples": 1000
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

## Usage

1. **Get Recommendations**: 
   - Enter a movie name in the text box
   - Click "Get Recommendations" or press Enter
   - View the top 5 recommended movies

2. **Evaluate Model**:
   - Click "Run Evaluation" in the evaluation section
   - View precision, recall, F1 score, and total samples

## Troubleshooting

- **API not accessible**: Make sure Flask server is running on port 5000
- **Model not loaded**: Check that all required .pkl and .pth files exist
- **Movie not found**: Try different movie names or check the suggestions
- **CORS errors**: The Flask app includes CORS headers for cross-origin requests