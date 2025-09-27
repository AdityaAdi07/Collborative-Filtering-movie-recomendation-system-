import torch
import torch.nn as nn
import pandas as pd
import pickle
from sklearn.metrics import precision_score, recall_score, f1_score
from torch.utils.data import DataLoader, TensorDataset

# ------------------------------
# Load encoders
# ------------------------------
with open("user_encoder.pkl", "rb") as f:
    user_encoder = pickle.load(f)
with open("item_encoder.pkl", "rb") as f:
    item_encoder = pickle.load(f)

# ------------------------------
# Load data
# ------------------------------
ratings = pd.read_csv("data/train_v2.csv")   # full dataset

# ✅ Quick fix: filter unseen movies
known_movies = set(item_encoder.classes_)

ratings = ratings[ratings["movie"].isin(known_movies)]

# Encode users and movies
ratings["user"] = user_encoder.transform(ratings["user"])
ratings["movie"] = item_encoder.transform(ratings["movie"])

X = torch.tensor(ratings[["user", "movie"]].values, dtype=torch.long)
y = torch.tensor((ratings["rating"].values >= 4).astype(int), dtype=torch.float32)  # binary relevance

dataset = TensorDataset(X, y)
dataloader = DataLoader(dataset, batch_size=64, shuffle=False)

# ------------------------------
# Load model (same as training)
# ------------------------------
class RecommenderNet(nn.Module):
    def __init__(self, n_users, n_movies, emb_size=50):
        super(RecommenderNet, self).__init__()
        self.user_emb = nn.Embedding(n_users, emb_size)
        self.movie_emb = nn.Embedding(n_movies, emb_size)
        self.fc = nn.Linear(emb_size, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        user = self.user_emb(x[:, 0])
        movie = self.movie_emb(x[:, 1])
        x = user * movie
        x = self.fc(x)
        return self.sigmoid(x)

n_users = len(user_encoder.classes_)
n_movies = len(item_encoder.classes_)

model = RecommenderNet(n_users, n_movies, emb_size=50)
model.load_state_dict(torch.load("recsys_model.pth", map_location="cpu"))
model.eval()

# ------------------------------
# Evaluate
# ------------------------------
y_true, y_pred = [], []

with torch.no_grad():
    for xb, yb in dataloader:
        outputs = model(xb).squeeze()
        preds = (outputs >= 0.5).int()
        y_true.extend(yb.tolist())
        y_pred.extend(preds.tolist())

precision = precision_score(y_true, y_pred)
recall = recall_score(y_true, y_pred)
f1 = f1_score(y_true, y_pred)

print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1 Score:  {f1:.4f}")
