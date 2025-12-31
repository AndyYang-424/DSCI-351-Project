import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Netflix & Movies Visualization", layout="wide")

@st.cache_data
def load_data():
    netflix = pd.read_csv("_netflix_titles.csv")
    movies = pd.read_csv("movies.csv")

    # handle possible column name differences for ratings
    if "vote_average" in movies.columns:
        rating_col = "vote_average"
    elif "rating_10" in movies.columns:
        rating_col = "rating_10"
        movies = movies.rename(columns={"rating_10": "vote_average"})
    else:
        raise ValueError("movies.csv must contain 'vote_average' or 'rating_10'.")

    return netflix, movies


netflix_df, movies_df = load_data()

st.title("Part 2.4 – Data Visualization (Streamlit)")

# Radio menu
option = st.radio(
    "Choose a visualization:",
    (
        "1. Movies vs TV Shows (netflix_titles.csv)",
        "2. Histogram of vote_average (movies.csv)",
        "3. Popularity vs vote_average scatter (movies.csv)",
        "4. Top 10 genres (movies.csv)",
        "5. MPAA/TV ratings distribution for Movies (netflix_titles.csv)",
    ),
)

# 1. Bar chart: Movies vs TV Shows
if option.startswith("1"):
    st.subheader("How many Movies vs TV Shows are in the Netflix dataset?")
    type_counts = netflix_df["type"].value_counts().sort_index()

    fig, ax = plt.subplots()
    ax.bar(type_counts.index, type_counts.values)
    ax.set_xlabel("Type")
    ax.set_ylabel("Count")
    ax.set_title("Count of Movies vs TV Shows")
    st.pyplot(fig)

# 2. Histogram of vote_average
elif option.startswith("2"):
    st.subheader("Distribution of Movie Ratings (vote_average)")
    # ensure we're using the right column name
    rating_col = "vote_average"
    ratings = movies_df[rating_col].dropna()

    fig, ax = plt.subplots()
    ax.hist(ratings, bins=20, edgecolor="black")
    ax.set_xlabel("Vote Average")
    ax.set_ylabel("Frequency")
    ax.set_title("Histogram of Movie Vote Averages")
    st.pyplot(fig)

# 3. Scatter plot: popularity vs vote_average
elif option.startswith("3"):
    st.subheader("Popularity vs Rating (vote_average)")
    rating_col = "vote_average"
    scatter_df = movies_df[[rating_col, "popularity"]].dropna()

    fig, ax = plt.subplots()
    ax.scatter(scatter_df[rating_col], scatter_df["popularity"], alpha=0.5)
    ax.set_xlabel("Vote Average")
    ax.set_ylabel("Popularity")
    ax.set_title("Popularity vs Vote Average")
    st.pyplot(fig)

# 4. Top 10 genres bar chart
elif option.startswith("4"):
    st.subheader("Top 10 Most Common Genres")

    # Split comma-separated genres into individual values
    all_genres = (
        movies_df["genres"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
    )
    genre_counts = all_genres.value_counts().head(10)

    fig, ax = plt.subplots()
    ax.bar(genre_counts.index, genre_counts.values)
    ax.set_xticklabels(genre_counts.index, rotation=45, ha="right")
    ax.set_xlabel("Genre")
    ax.set_ylabel("Count")
    ax.set_title("Top 10 Genres")
    st.pyplot(fig)

# 5. Pie chart of MPAA/TV ratings for Movies (top 5 + Other)
elif option.startswith("5"):
    st.subheader("Distribution of MPAA/TV Ratings for Movies (Top 5 + Other)")

    movies_only = netflix_df[netflix_df["type"] == "Movie"]
    rating_counts = movies_only["rating"].value_counts()

    top5 = rating_counts.head(5)
    other_sum = rating_counts.iloc[5:].sum()
    labels = list(top5.index) + (["Other"] if other_sum > 0 else [])
    sizes = list(top5.values) + ([other_sum] if other_sum > 0 else [])

    fig, ax = plt.subplots()
    ax.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90)
    ax.set_title("MPAA/TV Ratings Distribution for Movies")
    ax.axis("equal")  # make it a circle
    st.pyplot(fig)
