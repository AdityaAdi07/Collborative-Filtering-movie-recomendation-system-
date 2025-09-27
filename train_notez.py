import pandas as pd
import torch
import torch.nn as nn
from sklearn import preprocessing, model_selection
import numpy as np
import pickle

# ------------------------------
# 1. Load & Merge Data
# ------------------------------
ratings = pd.read_csv("data/train_v2.csv")  # user,movie,rating
movies = pd.read_csv("data/movies.csv")     # movieId,title,genres

# Merge on movieId (note: in train_v2 it's called "movie")
df = ratings.merge(movies, left_on="movie", right_on="movieId")

# Drop missing ratings
df = df.dropna(subset=["rating"])

# ------------------------------
# 2. Encode Users & Movies
# ------------------------------
lbl_user = preprocessing.LabelEncoder()
lbl_movie = preprocessing.LabelEncoder()

df["user_enc"] = lbl_user.fit_transform(df["user"])
df["movie_enc"] = lbl_movie.fit_transform(df["movieId"])

# Save encoders
with open("user_encoder.pkl", "wb") as f:
    pickle.dump(lbl_user, f)
with open("item_encoder.pkl", "wb") as f:
    pickle.dump(lbl_movie, f)

# Save movieId → encoded index map
movie_id_map = dict(zip(lbl_movie.classes_, range(len(lbl_movie.classes_))))
with open("movie_id_map.pkl", "wb") as f:
    pickle.dump(movie_id_map, f)

# ------------------------------
# 3. Train/Val Split
# ------------------------------
df_train, df_val = model_selection.train_test_split(
    df, test_size=0.2, random_state=42, stratify=df["rating"]
)

# ------------------------------
# 4. Dataset Class
# ------------------------------
class MovieData(torch.utils.data.Dataset):
    def __init__(self, users, movies, ratings):
        self.users = users
        self.movies = movies
        self.ratings = ratings

    def __len__(self):
        return len(self.users)

    def __getitem__(self, idx):
        return {
            "user": torch.tensor(self.users[idx], dtype=torch.long),
            "movie": torch.tensor(self.movies[idx], dtype=torch.long),
            "rating": torch.tensor(self.ratings[idx], dtype=torch.float),
        }

# ------------------------------
# 5. Model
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

# ------------------------------
# 6. Training Loop
# ------------------------------
def train_model():
    train_dataset = MovieData(
        df_train["user_enc"].values,
        df_train["movie_enc"].values,
        df_train["rating"].values,
    )
    val_dataset = MovieData(
        df_val["user_enc"].values,
        df_val["movie_enc"].values,
        df_val["rating"].values,
    )

    train_loader = torch.utils.data.DataLoader(train_dataset, batch_size=1024, shuffle=True)
    val_loader = torch.utils.data.DataLoader(val_dataset, batch_size=1024)

    model = MFModel(len(lbl_user.classes_), len(lbl_movie.classes_))
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

    for epoch in range(10):
        model.train()
        total_loss = 0
        for batch in train_loader:
            optimizer.zero_grad()
            preds = model(batch["user"], batch["movie"])
            loss = criterion(preds, batch["rating"])
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        # Validation
        model.eval()
        val_preds, val_targets = [], []
        with torch.no_grad():
            for batch in val_loader:
                preds = model(batch["user"], batch["movie"])
                val_preds.extend(preds.numpy())
                val_targets.extend(batch["rating"].numpy())

        rmse = np.sqrt(((np.array(val_preds) - np.array(val_targets)) ** 2).mean())
        print(f"Epoch {epoch+1}: Train Loss={total_loss/len(train_loader):.4f}, Val RMSE={rmse:.4f}")

    torch.save(model.state_dict(), "recsys_model.pth")
    print("✅ Training complete, model saved as recsys_model.pth")

if __name__ == "__main__":
    train_model()
