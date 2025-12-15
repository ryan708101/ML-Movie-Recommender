import pandas as pd
import pickle
import ast
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load data
movies = pd.read_csv("tmdb_5000_movies.csv")
credits = pd.read_csv("tmdb_5000_credits.csv")

movies = movies.merge(credits, on="title")

# Helper function
def convert(text):
    return [i["name"] for i in ast.literal_eval(text)]

# Process columns
movies["genres"] = movies["genres"].apply(convert)
movies["keywords"] = movies["keywords"].apply(convert)
movies["cast"] = movies["cast"].apply(lambda x: convert(x)[:3])
movies["crew"] = movies["crew"].apply(
    lambda x: [i["name"] for i in ast.literal_eval(x) if i["job"] == "Director"]
)

# Create tags
movies["tags"] = (
    movies["overview"].fillna("") + " " +
    movies["genres"].apply(" ".join) + " " +
    movies["keywords"].apply(" ".join) + " " +
    movies["cast"].apply(" ".join) + " " +
    movies["crew"].apply(" ".join)
)

movies["tags"] = movies["tags"].str.lower()

# Vectorization
cv = CountVectorizer(max_features=5000, stop_words="english")
vectors = cv.fit_transform(movies["tags"]).toarray()

# Similarity matrix
similarity = cosine_similarity(vectors)

# Save pickle files
pickle.dump(movies, open("movies.pkl", "wb"))
pickle.dump(similarity, open("similarity.pkl", "wb"))

print("✅ movies.pkl and similarity.pkl created successfully")
