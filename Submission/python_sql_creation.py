from sqlalchemy import create_engine, text
import pandas as pd
import math
# import password

def connect():
    # Connect to the MySQL database
    # Enter your own credentials below:
    user = "yumoyang"
    connection = "tacmysql.usc.edu"
    # passw = password.password_return() #ignore
    passw = "4450473622"
    # can enter your password here
    engine = create_engine(f"mysql+mysqlconnector://{user}:{passw}@{connection}/{user}")
    return engine

def create_mysql_tables(engine):
    # Define your SQL statements
    drop_Person = "DROP TABLE IF EXISTS Person;"
    drop_Director = "DROP TABLE IF EXISTS Director;"
    drop_Cast = "DROP TABLE IF EXISTS Cast;"
    drop_NetflixShow = "DROP TABLE IF EXISTS NetflixShow;"
    drop_Genre = "DROP TABLE IF EXISTS Genre;"
    drop_Direct = "DROP TABLE IF EXISTS Direct;"
    drop_BelongTo = "DROP TABLE IF EXISTS BelongTo;"
    drop_ActIn = "DROP TABLE IF EXISTS ActIn;"


    create_Person = """
    CREATE TABLE Person (
        Person_id INT AUTO_INCREMENT PRIMARY KEY,
        Full_name VARCHAR(100) NOT NULL,
        Date_of_Birth DATE,
        Nationality VARCHAR(100)
    );
    """

    create_Director = """
    CREATE TABLE Director (
        Person_ID INT PRIMARY KEY,
        production_company VARCHAR(200),
        FOREIGN KEY (Person_ID) REFERENCES Person(Person_ID) ON DELETE CASCADE
    );
    """

    create_Cast = """
    CREATE TABLE Cast (
        Person_ID   INT PRIMARY KEY,
        agent_name  VARCHAR(200),
        FOREIGN KEY (Person_ID) REFERENCES Person(Person_ID) ON DELETE CASCADE
    );
    """

    create_NetflixShow = """
    CREATE TABLE NetflixShow (
        Show_ID   VARCHAR(10) PRIMARY KEY,
        title  VARCHAR(300) NOT NULL,
        Release_Year INT,
        rating DECIMAL(3,1)
    );
    """

    create_Genre = """
    CREATE TABLE Genre (
        Genre_ID    INT AUTO_INCREMENT PRIMARY KEY,
        name    VARCHAR(100) NOT NULL,
        description VARCHAR(10000)
    );
    """

    # tables for relationships

    create_Direct = """
    CREATE TABLE Direct (
        Person_ID   INT NOT NULL,
        Show_ID VARCHAR(10) NOT NULL,
        PRIMARY KEY (Person_ID, Show_ID),
        FOREIGN KEY (Person_ID) REFERENCES Director(Person_ID) ON DELETE CASCADE,
        FOREIGN KEY (Show_ID) REFERENCES NetflixShow(Show_ID) ON DELETE CASCADE
    );
    """

    create_ActIn = """
    CREATE TABLE ActIn (
        Person_ID   INT NOT NULL,
        Show_ID VARCHAR(10) NOT NULL,
        PRIMARY KEY (Person_ID, Show_ID),
        FOREIGN KEY (Person_ID) REFERENCES Person(Person_ID) ON DELETE CASCADE,
        FOREIGN KEY (Show_ID) REFERENCES NetflixShow(Show_ID) ON DELETE CASCADE
    );
    """

    create_BelongTo = """
    CREATE TABLE BelongTo (
        Genre_ID INT NOT NULL,
        Show_ID  VARCHAR(10) NOT NULL,
        PRIMARY KEY (Genre_ID, Show_ID),
        FOREIGN KEY (Genre_ID) REFERENCES Genre(Genre_ID) ON DELETE CASCADE,
        FOREIGN KEY (Show_ID) REFERENCES NetflixShow(Show_ID) ON DELETE CASCADE
    );
    """

    # Execute the SQL commands
    with engine.connect() as conn:
        conn.execute(text("USE yumoyang;"))
        print("Dropping existing tables...")
        conn.execute(text(drop_Direct))
        conn.execute(text(drop_BelongTo))
        conn.execute(text(drop_ActIn))
        conn.execute(text(drop_Director))
        conn.execute(text(drop_Cast))
        conn.execute(text(drop_Genre))
        conn.execute(text(drop_NetflixShow))
        conn.execute(text(drop_Person))
        conn.commit()


        print("Creating new tables...")
        conn.execute(text(create_Person))
        conn.execute(text(create_Director))
        conn.execute(text(create_Cast))
        conn.execute(text(create_NetflixShow))
        conn.execute(text(create_Genre))
        conn.execute(text(create_Direct))
        conn.execute(text(create_BelongTo))
        conn.execute(text(create_ActIn))
        conn.commit()


    print("All tables created successfully!")

def populate_from_csv(engine, csv_path, max_rows=100):
    # Read and limit rows (assignment wants ~30–100 rows)
    df = pd.read_csv(csv_path).head(max_rows)


    def is_null(x):
        return x is None or (isinstance(x, float) and math.isnan(x))

    def split_names(s):
        if not isinstance(s, str):
            return []
        return [name.strip() for name in s.split(",") if name.strip()]

    def first_country(row):
        # try Netflix country, then collected country
        val = row.get("country_netflix")
        if not isinstance(val, str) or not val.strip():
            val = row.get("country_collected")
        if not isinstance(val, str):
            return None
        return val.split(",")[0].strip()

    person_cache = {}   # name -> Person_ID
    director_cache = set()  # Person_IDs that are Directors
    cast_cache = set()      # Person_IDs that are Cast members
    genre_cache = {}   # genre name -> Genre_ID
    show_cache = set() # Show_IDs already inserted

    with engine.begin() as conn:
        conn.execute(text("USE yumoyang;"))

        for _, row in df.iterrows():
            # NetflixShow
            show_id_raw = row.get("show_id_netflix")

            if is_null(show_id_raw):
                # if show_id is missing, skip this row
                continue

            show_id = str(show_id_raw).strip().lower()  # e.g. "s2037"

            # title is required by our schema
            title = row.get("title")
            if not isinstance(title, str) or not title.strip():
                continue
            title = title.strip()

            # release_year can be float; convert safely
            release_year = row.get("release_year")
            if not is_null(release_year):
                release_year = int(release_year)
            else:
                release_year = None

            # Use vote_average (0–10) as our numeric rating
            rating = row.get("vote_average")
            if is_null(rating):
                rating = None
            else:
                rating = float(rating)

            if show_id not in show_cache:
                conn.execute(
                    text("""
                        INSERT INTO NetflixShow (Show_ID, Title, Release_Year, Rating)
                        VALUES (:sid, :title, :year, :rating)
                    """),
                    {"sid": show_id, "title": title,
                     "year": release_year, "rating": rating}
                )
                show_cache.add(show_id)

            # Genres & BelongTo
            genres_val = row.get("genres")
            if not isinstance(genres_val, str) or not genres_val.strip():
                genres_val = row.get("listed_in")

            if isinstance(genres_val, str):
                for g in genres_val.split(","):
                    gname = g.strip()
                    if not gname:
                        continue

                    if gname not in genre_cache:
                        result = conn.execute(
                            text("""
                                INSERT INTO Genre (Name, Description)
                                VALUES (:name, NULL)
                            """),
                            {"name": gname}
                        )
                        genre_id = result.lastrowid
                        genre_cache[gname] = genre_id
                    else:
                        genre_id = genre_cache[gname]

                    conn.execute(
                        text("""
                            INSERT INTO BelongTo (Genre_ID, Show_ID)
                            VALUES (:gid, :sid)
                        """),
                        {"gid": genre_id, "sid": show_id}
                    )

            # Directors & Direct
            nat = first_country(row)

            director_str = row.get("director_netflix")
            if not isinstance(director_str, str) or not director_str.strip():
                director_str = row.get("director_collected")

            for dname in split_names(director_str):
                # ensure person exists
                if dname not in person_cache:
                    result = conn.execute(
                        text("""
                            INSERT INTO Person (Full_name, Date_of_Birth, Nationality)
                            VALUES (:name, NULL, :nat)
                        """),
                        {"name": dname, "nat": nat}
                    )
                    pid = result.lastrowid
                    person_cache[dname] = pid
                else:
                    pid = person_cache[dname]

                # ensure in Director table
                if pid not in director_cache:
                    conn.execute(
                        text("""
                            INSERT INTO Director (Person_ID, production_company)
                            VALUES (:pid, NULL)
                        """),
                        {"pid": pid}
                    )
                    director_cache.add(pid)

                # relation: Direct
                conn.execute(
                    text("""
                        INSERT INTO Direct (Person_ID, Show_ID)
                        VALUES (:pid, :sid)
                    """),
                    {"pid": pid, "sid": show_id}
                )

            # Cast & ActIn
            cast_str = row.get("cast_netflix")
            if not isinstance(cast_str, str) or not cast_str.strip():
                cast_str = row.get("cast_collected")

            for cname in split_names(cast_str):
                if cname not in person_cache:
                    result = conn.execute(
                        text("""
                            INSERT INTO Person (Full_name, Date_of_Birth, Nationality)
                            VALUES (:name, NULL, :nat)
                        """),
                        {"name": cname, "nat": nat}
                    )
                    pid = result.lastrowid
                    person_cache[cname] = pid
                else:
                    pid = person_cache[cname]

                if pid not in cast_cache:
                    conn.execute(
                        text("""
                            INSERT INTO Cast (Person_ID, agent_name)
                            VALUES (:pid, NULL)
                        """),
                        {"pid": pid}
                    )
                    cast_cache.add(pid)

                conn.execute(
                    text("""
                        INSERT INTO ActIn (Person_ID, Show_ID)
                        VALUES (:pid, :sid)
                    """),
                    {"pid": pid, "sid": show_id}
                )

    print("Finished populating tables from CSV!")



def main():
    engine = connect()
    print("After engine function")
    create_mysql_tables(engine)
    print("After table creation")
    populate_from_csv(engine, "cleaned_netflix_movies.csv")
    print("After value insertion")

    #  enter entity instances to empty tables




if __name__ == "__main__":
    main()
