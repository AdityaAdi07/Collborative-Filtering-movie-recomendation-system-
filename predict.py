import torch
import torch.nn as nn
import pandas as pd
import pickle
from difflib import get_close_matches

# ------------------------------
# 1. Load Movies & Encoders
# ------------------------------
movies = pd.read_csv("data/movies.csv")

with open("user_encoder.pkl", "rb") as f:
    user_encoder = pickle.load(f)
with open("item_encoder.pkl", "rb") as f:
    movie_encoder = pickle.load(f)
with open("movie_id_map.pkl", "rb") as f:
    movie_id_map = pickle.load(f)

num_users = len(user_encoder.classes_)
num_movies = len(movie_encoder.classes_)

# ------------------------------
# 2. Model (same as training)
# ------------------------------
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

model = MFModel(num_users, num_movies)
model.load_state_dict(torch.load("recsys_model.pth", map_location="cpu"))
model.eval()

# ------------------------------
# 3. Recommend Function
# ------------------------------
def recommend_movies(input_movie, top_n=5):
    all_titles = movies["title"].tolist()
    matches = get_close_matches(input_movie, all_titles, n=1, cutoff=0.5)

    if not matches:
        print(f"❌ Movie '{input_movie}' not found in dataset")
        return

    movie_title = matches[0]
    movie_row = movies[movies["title"] == movie_title].iloc[0]
    movie_id = movie_row["movieId"]

    # Map movieId → encoded index
    if movie_id not in movie_id_map:
        print(f"⚠️ Movie '{movie_title}' not in training set.")
        return
    movie_idx = movie_id_map[movie_id]

    # Pick a dummy user for now
    user_idx = 0

    # Predict scores for all movies
    movie_indices = torch.arange(num_movies)
    user_tensor = torch.tensor([user_idx] * num_movies)
    scores = model(user_tensor, movie_indices).detach().numpy()

    # Sort & recommend
    top_indices = scores.argsort()[::-1][:top_n+1]

    print(f"\n🎬 Because you liked '{movie_title}', we recommend:")
    for idx in top_indices:
        rec_id = movie_encoder.inverse_transform([idx])[0]
        rec_title = movies[movies["movieId"] == rec_id]["title"].values[0]
        if rec_title != movie_title:
            print(f"👉 {rec_title}")

# ------------------------------
# 4. Run
# ------------------------------
if __name__ == "__main__":
    user_input = input("Enter a movie name you like: ")
    recommend_movies(user_input, top_n=5)
