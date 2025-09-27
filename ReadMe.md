# 🎬 Movie Recommendation System  

## 🌟 Goal  
The primary goal of this project is to **build a personalized movie recommendation system** that suggests relevant movies to users based on their preferences. By leveraging collaborative filtering techniques and neural networks, the system learns patterns from user ratings and predicts movies they are likely to enjoy.  

This project is not just about building a recommender—it demonstrates how real-world recommendation engines (like those used in Netflix or Amazon Prime) can be implemented from scratch, trained on open datasets, and evaluated using industry-standard metrics.  

---

## 🚀 Project Overview  
- **Training**: Built on user–movie rating datasets (`train_v2.csv` + `movies.csv`), the system learns embeddings for both users and movies.  
- **Prediction**: A user enters a movie they like, and the model returns similar recommendations.  
- **Evaluation**: The system evaluates performance using metrics such as **Precision**, **Recall**, and **F1-score**.  
- **Deployment**: Instead of a terminal-only app, the system is designed to run via **Flask APIs** and serve a **frontend** where users can interact with recommendations on `localhost`.  

---

## 🏗️ Components  
1. **Training (`train_notez.py`)**  
   - Preprocesses data.  
   - Builds the recommendation model.  
   - Trains and saves model weights (`recsys_model.pth`).  

2. **Prediction (`predict.py` / Flask API)**  
   - Loads trained model and encoders.  
   - Accepts user input (movie name).  
   - Returns top-N recommended movies.  

3. **Evaluation (`evaluate.py` / Flask API)**  
   - Reloads trained model.  
   - Tests recommendations against held-out data.  
   - Outputs metrics: Precision, Recall, F1.  

4. **Frontend (HTML/CSS/JS)**  
   - Two sections:  
     - **Movie Recommendation** → Input + Results.  
     - **Evaluation** → Button + Metrics table.  
   - Communicates with backend via API calls.  

---

## 📊 Dataset Used  
- **MovieLens Dataset** (publicly available).  
- **Files included**:  
  - `train_v2.csv` → user IDs, movie IDs, ratings.  
  - `movies.csv` → movie IDs, titles, genres.  
  - `train_merged.csv` → merged file (ratings + movie titles).  

---

## ⚡ Key Features  
- End-to-end pipeline: **Data → Model → API → Frontend**.  
- Trained recommendation engine with neural embeddings.  
- Evaluation with industry metrics.  
- Frontend for intuitive user interaction.  

---

## 🎯 Why This Matters  
Recommendation systems are the backbone of **modern digital platforms**—whether it’s movies, music, e-commerce, or education.  

This project illustrates:  
- How to build a **scalable recommendation engine** from scratch.  
- How to make it **user-facing** with an interactive frontend.  
- How to **quantify performance** using evaluation metrics.  

By simulating a real-world system, it bridges the gap between academic learning and production-ready solutions.  
