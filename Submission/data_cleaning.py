import pandas as pd


def identify_null(df):
    print(df)
    print(df.info())
    print(df.isnull().sum())
    print()
    print()

def match_type(merged):
    non_null = merged[(merged["type_netflix"].isna() == False) & (merged["type_collected"].isna() == False)]
    type_conflicts = non_null[non_null["type_netflix"] != non_null["type_collected"]][["title", "release_year", "type_netflix", "type_collected"]]

    print(type_conflicts.shape)
    print(type_conflicts[['title', 'type_netflix', 'type_collected']])

def main():
    # Part 2-1 read in the data
    # Part 2-5-a
    nt = pd.read_csv("_netflix_titles.csv")
    mv = pd.read_csv("movies.csv")
    tv = pd.read_csv("tv_shows.csv")
    df_list = [nt, mv, tv]

    # Part 2-2 Handle missing values in each dataframe
    # Part 2-2-a Identify missing or null values using isnull(), isna(), or info().
    # print("Inspect data:")
    # for df in df_list:
    #     identify_null(df)

    # Part 2-2-b drop the duration column
    for df in df_list :
        if "duration" in df:
            df = df.drop(["duration"], axis = 1, inplace = True)

    # check
    # print("After dropping duration")
    # for df in df_list:
    #     identify_null(df)

    # Part 2-2-c impute basic values for non-essential fields
    # fill missing description with empty string '',
    #      missing country with 'Not Specified'
    for df in df_list:
        df["description"].fillna("", inplace = True)
        df["country"].fillna("Not Specified", inplace = True)
        df["director"].fillna("Not Specified", inplace = True)
        df["cast"].fillna("Not Specified", inplace = True)

    nt["listed_in"] = nt["listed_in"].fillna("Not Specified")
    nt["rating"] = nt["rating"].fillna("Not Specified")

    tv["genres"] = tv["genres"].fillna("Not Specified")
    mv["genres"] = mv["genres"].fillna("Not Specified")


    # check
    # for df in df_list:
    #     identify_null(df)


    # Part 2-3 Type conversion in each dataframe
    for df in df_list:

        # a. Convert date_ added to a proper datetime format using pd.to_datetime().
        df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
        # b. Keep only the date part of the datetime in the date_added column.
        df["date_added"] = df["date_added"].dt.date
        # c. Standardize categorical text (e.g., type to lowercase, title to lowercase).
        # here we just convert every categorical text to lower case

        # Extra Credit: We can use .strip() to remove the starting and trailing whitespace
        # Part 2-5-b
        df["type"] = df["type"].str.lower().str.strip()
        # print(df["type"])
        df["title"] = df["title"].str.lower().str.strip()
        # print(df["title"])
        df["director"] = df["director"].str.lower().str.strip()
        # print(df["director"])
        df["cast"] = df["cast"].str.lower().str.strip()
        # print(df["cast"])
        df["country"] = df["country"].str.lower().str.strip()
        # print(df["country"])
        if "genres" in df.columns:
            df["genres"] = df["genres"].str.lower().str.strip()
            # print(df["genres"])
        if "language" in df.columns:
            df["language"] = df["language"].str.lower().str.strip()
            # print(df["language"])
        if "listed_in" in df.columns:
            df["listed_in"] = df["listed_in"].str.lower().str.strip()
            # print(df['listed_in'])
        df["description"] = df["description"].str.lower().str.strip()
        # print(df["description"])

    # Concatenate the movies and tv_shows vertically
    combined = pd.concat([mv, tv], ignore_index = True)
    # print(combined)
    # identify_null(combined)



    # for df in df_list:
    #     identify_null(df)

    # step 6 Merge
    merged = nt.merge(combined, how="outer", on=["title", "release_year"], suffixes=("_netflix", "_collected"))

    # print(merged)
    # identify_null(merged)
    # print(merged.describe())

    # Extra Credit: Remove Duplicates
    # Remove rows with same title, release_year
    merged = merged.drop_duplicates(subset=["title", "release_year"])

    # identify_null(merged)
    # print(merged.describe())

    # Extra Credit: Check for a same title, if type_netflix == type_collected
    # match_type(merged)
    # check for non-null columns



    # Extra Credit: Discuss “rating_netflix” and “rating_collected”
    # print(merged[['title', 'rating_netflix', 'rating_collected']].head(20))


    # 8 Export the Cleaned Data
    merged.to_csv("cleaned_netflix_movies.csv", index=False)

    print("The file is successfully created")

if __name__ == "__main__":
    main()



