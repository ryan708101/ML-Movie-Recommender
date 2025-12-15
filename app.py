import os
import pickle
import streamlit as st
import pandas as pd
import time

# ---------------- Page Config ----------------
st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

# ---------------- Custom CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&display=swap');

* { 
    font-family: 'Poppins', sans-serif; 
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

/* Animated Background */
.stApp {
    background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #0f0c29);
    background-size: 400% 400%;
    animation: gradientShift 15s ease infinite;
}

@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Main Title with Pulse Animation */
.main-title {
    text-align: center;
    background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: clamp(2.5rem, 8vw, 4rem);
    font-weight: 900;
    margin-bottom: 0.5rem;
    animation: titlePulse 3s ease-in-out infinite, fadeInDown 1s ease-out;
    text-shadow: 0 0 40px rgba(102, 126, 234, 0.5);
    letter-spacing: 2px;
    padding: 0 1rem;
}

@keyframes titlePulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.05); }
}

@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-50px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Subtitle */
.subtitle {
    text-align: center;
    color: #c8c8c8;
    font-size: clamp(1rem, 3vw, 1.3rem);
    margin-bottom: 2rem;
    animation: fadeIn 1.5s ease-in;
    font-weight: 300;
    letter-spacing: 1px;
    padding: 0 1rem;
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

/* Recommendations Header */
.recommendations-header {
    text-align: center;
    font-size: clamp(1.8rem, 5vw, 2.4rem);
    font-weight: 800;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-top: 3rem;
    animation: fadeInScale 1s ease-out;
    letter-spacing: 1px;
    padding: 0 1rem;
}

@keyframes fadeInScale {
    from { opacity: 0; transform: scale(0.8); }
    to { opacity: 1; transform: scale(1); }
}

/* Selected Movie Display with Glow */
.selected-movie-display {
    text-align: center;
    color: white;
    font-size: clamp(1.5rem, 4vw, 2rem);
    margin-top: 1.5rem;
    animation: glowPulse 2s ease-in-out infinite, slideIn 0.8s ease-out;
    padding: 1.5rem;
    background: rgba(20, 20, 40, 0.5);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    border: 2px solid rgba(102, 126, 234, 0.3);
    max-width: 90%;
    margin-left: auto;
    margin-right: auto;
}

@keyframes glowPulse {
    0%, 100% { 
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.3);
        text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
    }
    50% { 
        box-shadow: 0 0 40px rgba(118, 75, 162, 0.6);
        text-shadow: 0 0 20px rgba(102, 126, 234, 0.8);
    }
}

@keyframes slideIn {
    from { opacity: 0; transform: translateX(-50px); }
    to { opacity: 1; transform: translateX(0); }
}

/* Movie Name Card with Hover Effect */
.movie-name {
    color: white;
    font-size: clamp(1.2rem, 3.5vw, 1.6rem);
    font-weight: 600;
    text-align: center;
    margin: 12px auto;
    padding: 1.5rem 2rem;
    background: rgba(30, 30, 50, 0.6);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    border: 2px solid rgba(102, 126, 234, 0.2);
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    animation: cardSlideUp 0.8s ease-out backwards;
    position: relative;
    overflow: hidden;
    max-width: 95%;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

@keyframes cardSlideUp {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Staggered Animation Delays */
.movie-name:nth-child(1) { animation-delay: 0.1s; }
.movie-name:nth-child(2) { animation-delay: 0.2s; }
.movie-name:nth-child(3) { animation-delay: 0.3s; }
.movie-name:nth-child(4) { animation-delay: 0.4s; }
.movie-name:nth-child(5) { animation-delay: 0.5s; }

/* Shine Effect on Hover */
.movie-name::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: linear-gradient(45deg, transparent, rgba(102, 126, 234, 0.15), transparent);
    transform: rotate(45deg);
    transition: all 0.6s;
}

.movie-name:hover::before {
    left: 100%;
}

.movie-name:hover {
    transform: translateY(-10px) scale(1.02);
    box-shadow: 0 15px 45px rgba(102, 126, 234, 0.5);
    border-color: rgba(102, 126, 234, 0.6);
}

/* Button Styling with Animations */
.stButton>button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    border: none !important;
    padding: 1rem 3rem !important;
    font-size: clamp(1rem, 3vw, 1.2rem) !important;
    font-weight: 700 !important;
    border-radius: 40px !important;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    box-shadow: 0 6px 30px rgba(102, 126, 234, 0.5) !important;
    position: relative !important;
    overflow: hidden !important;
    letter-spacing: 1px !important;
    animation: buttonPulse 2s ease-in-out infinite !important;
    width: 100% !important;
}

@keyframes buttonPulse {
    0%, 100% { box-shadow: 0 6px 30px rgba(102, 126, 234, 0.5); }
    50% { box-shadow: 0 6px 40px rgba(102, 126, 234, 0.8), 0 0 20px rgba(118, 75, 162, 0.6); }
}

.stButton>button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s;
}

.stButton>button:hover::before {
    left: 100%;
}

.stButton>button:hover {
    transform: translateY(-5px) scale(1.05) !important;
    box-shadow: 0 10px 50px rgba(102, 126, 234, 0.8) !important;
}

.stButton>button:active {
    transform: translateY(-2px) scale(1.02) !important;
}

/* Footer Styling */
.footer {
    text-align: center;
    margin-top: 3rem;
    color: #aaa;
    font-size: clamp(0.9rem, 2vw, 1rem);
    animation: fadeIn 2s ease-in;
    padding: 1rem;
}

/* Selectbox Styling */
.stSelectbox label {
    color: #c8c8c8 !important;
    font-size: clamp(1rem, 3vw, 1.2rem) !important;
    font-weight: 600 !important;
}

.stSelectbox div[data-baseweb="select"] {
    background: rgba(30, 30, 50, 0.6) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 15px !important;
    border: 2px solid rgba(102, 126, 234, 0.3) !important;
    transition: all 0.3s ease !important;
}

.stSelectbox div[data-baseweb="select"]:hover {
    border-color: rgba(102, 126, 234, 0.6) !important;
    box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3) !important;
}

/* Loading Spinner */
.stSpinner > div {
    border-top-color: #667eea !important;
}

/* Responsive Adjustments */
@media (max-width: 768px) {
    .main-title {
        font-size: 2.5rem;
        letter-spacing: 1px;
    }

    .subtitle {
        font-size: 1rem;
    }

    .recommendations-header {
        font-size: 1.8rem;
    }

    .selected-movie-display {
        font-size: 1.5rem;
        padding: 1rem;
    }

    .movie-name {
        font-size: 1.2rem;
        padding: 1rem 1.5rem;
        margin: 10px auto;
    }

    .stButton>button {
        padding: 0.8rem 2rem !important;
        font-size: 1rem !important;
    }
}

@media (max-width: 480px) {
    .main-title {
        font-size: 2rem;
    }

    .subtitle {
        font-size: 0.9rem;
    }

    .recommendations-header {
        font-size: 1.5rem;
    }

    .selected-movie-display {
        font-size: 1.3rem;
        padding: 0.8rem;
    }

    .movie-name {
        font-size: 1.1rem;
        padding: 0.8rem 1rem;
    }

    .footer {
        font-size: 0.85rem;
    }
}

/* Custom Scrollbar */
::-webkit-scrollbar {
    width: 10px;
}

::-webkit-scrollbar-track {
    background: rgba(15, 12, 41, 0.5);
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}

/* Hide Streamlit Elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------- Paths ----------------
BASE_DIR = "/Users/ryansinha/Desktop/ ML-learn/ movie-recommender-system"
MOVIES_PKL = os.path.join(BASE_DIR, "movies.pkl")
SIM_PKL = os.path.join(BASE_DIR, "similarity.pkl")


# ---------------- Load Data ----------------
@st.cache_data(show_spinner=False)
def load_data():
    movies = pickle.load(open(MOVIES_PKL, "rb"))
    similarity = pickle.load(open(SIM_PKL, "rb"))
    return movies, similarity


# ---------------- Recommendation Logic ----------------
def recommend(movie_title: str, movies: pd.DataFrame, similarity):
    index_list = movies.index[movies["title"] == movie_title].tolist()
    if not index_list:
        return []

    index = index_list[0]
    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x: x[1]
    )

    return [movies.iloc[i[0]]["title"] for i in distances[1:6]]


# ---------------- App Start ----------------
movies, similarity = load_data()

st.markdown('<h1 class="main-title">🎬 MOVIE RECOMMENDER</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Discover similar movies </p>', unsafe_allow_html=True)

# ---------------- Movie Selection ----------------
movie_list = movies["title"].dropna().unique()
selected_movie = st.selectbox("🔍 Select a movie", movie_list)

st.markdown(f"""
<div class="selected-movie-display">
🎯 <b>{selected_movie}</b>
</div>
""", unsafe_allow_html=True)

# ---------------- Button ----------------
st.markdown("<br>", unsafe_allow_html=True)
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    show = st.button("✨ DISCOVER SIMILAR MOVIES ✨", use_container_width=True)

# ---------------- Recommendations ----------------
if show:
    with st.spinner("🎬 Analyzing your taste..."):
        time.sleep(0.5)
        names = recommend(selected_movie, movies, similarity)

    if not names:
        st.warning("⚠️ No recommendations found.")
    else:
        st.markdown('<h2 class="recommendations-header">🌟 RECOMMENDED MOVIES 🌟</h2>', unsafe_allow_html=True)
        for name in names:
            st.markdown(f'<div class="movie-name">🎬 {name}</div>', unsafe_allow_html=True)

# ---------------- Footer ----------------
st.markdown("""
<div class="footer">
</div>
""", unsafe_allow_html=True)