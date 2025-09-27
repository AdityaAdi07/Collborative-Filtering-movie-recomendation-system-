import tez
import pandas as pd
from sklearn import model_selection
import torch
import torch.nn as nn
from sklearn import metrics, preprocessing
import numpy as np

class MovieData:
    def __init__(self, users, movies, ratings):
        self.users = users
        self.movies = movies
        self.ratings = ratings

    def __len__(self):
        return len(self.users)

    def __getitem__(self, item):
        user = self.users[item]
        movie = self.movies[item]
        rating = self.ratings[item]
        return {"user": torch.tensor(user, dtype=torch.long), 
        "movie": torch.tensor(movie, dtype=torch.long), 
        "rating": torch.tensor(rating, dtype=torch.float)}


class RecSysModel(tez.Model):
    def __init__(self, n_users, n_movies):
        super().__init__()
        self.user_embedding = nn.Embedding(n_users, 32)
        self.movie_embedding = nn.Embedding(n_movies, 32)
        self.output = nn.Linear(64, 1)
        self.step_scheduler_after= "epoch"

    def fetch_optimizer(self):
        opt= torch.optim.Adam(self.parameters(), lr=1e-3)
        return opt

    def fetch_scheduler(self):
        sch= torch.optim.lr_scheduler.StepLR(self.optimizer, step_size=5, gamma=0.3)
        return sch

    def monitor_metrics(self,output,rating):
        output= output.detach().cpu().numpy()
        rating= rating.detach().cpu().numpy()
        return {
            'rmse': np.sqrt(metrics.mean_squared_error(rating, output))
        }

    def forward(self, user, movie, rating):
        user_embedding = self.user_embedding(user)
        movie_embedding = self.movie_embedding(movie)
        output= torch.cat([user_embedding, movie_embedding], dim=1)
        output= self.output(output)

        loss= nn.MSELoss()(output, rating.view(-1, 1))
        calc_metrics= self.monitor_metrics(output, rating)
        return output,loss, metrics
        

def train():
    df= pd.read_csv("data/train_v2.csv")
    lbl_user= preprocessing.LabelEncoder()
    lbl_movie= preprocessing.LabelEncoder()

    df.user= lbl_user.fit_transform(df.user)
    df.movie= lbl_movie.fit_transform(df.movie)
    
    df_train, df_val = model_selection.train_test_split(df, test_size=0.2, random_state=42, stratify=df.rating.values)

    train_data = MovieData(users=df_train.user.values, movies=df_train.movie.values, ratings=df_train.rating.values)
    val_data = MovieData(users=df_val.user.values, movies=df_val.movie.values, ratings=df_val.rating.values)

    model= RecSysModel(n_users= len(lbl_user.classes_), n_movies= len(lbl_movie.classes_))
    model.to("cpu")
    model.fit(
        train_data,
        val_data,
        train_bs=1024,
        valid_bs=1024,
        fp16=True
    )

if __name__ == "__main__":
    train()