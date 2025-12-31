from sqlalchemy import create_engine, text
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


def mysql_query_examples(engine):
    with engine.connect() as conn:
        conn.execute(text("USE yumoyang;"))
        query1 = """
            SELECT  g.Name  AS genre,
            COUNT(DISTINCT ns.Show_ID) AS num_titles,
            AVG(ns.Rating)     AS avg_rating
            FROM Genre g
            JOIN BelongTo b   ON g.Genre_ID = b.Genre_ID
            JOIN NetflixShow ns ON b.Show_ID = ns.Show_ID
            GROUP BY g.Genre_ID, g.Name
            ORDER BY avg_rating DESC
            LIMIT 5;
            """
        result1 = conn.execute(text(query1))
        print("Query 1 results:")

        for row in result1.fetchall():
            print(row)

        print(f"\n---- Q1: EXPLAIN ----")
        explain_sql = "EXPLAIN " + query1
        for row in conn.execute(text(explain_sql)):
            print(row)



        conn.execute(text("USE yumoyang;"))
        query2 = """
            SELECT p.Nationality AS country,
            COUNT(ns.Show_ID) AS num_titles,
            AVG(ns.Rating) AS avg_rating
            FROM Person p
            JOIN Director d ON p.Person_ID = d.Person_ID
            JOIN Direct di ON d.Person_ID = di.Person_ID
            JOIN NetflixShow ns ON di.Show_ID = ns.Show_ID
            GROUP BY p.Nationality
            ORDER BY avg_rating DESC
            LIMIT 2;
            """
        result2 = conn.execute(text(query2))
        print("Query 2 results:")
        for row in result2.fetchall():
            print(row)

        print(f"\n---- Q2: EXPLAIN ----")
        explain_sql = "EXPLAIN " + query2
        for row in conn.execute(text(explain_sql)):
            print(row)

        conn.execute(text("USE yumoyang;"))
        query3 = """
        SELECT Release_Year,
        COUNT(*)    AS num_titles,
        AVG(rating) AS avg_rating
        FROM NetflixShow
        WHERE rating IS NOT NULL
        AND Release_Year IS NOT NULL
        GROUP BY Release_Year
        ORDER BY avg_rating DESC
        LIMIT 5;
        """
        result3 = conn.execute(text(query3))




        print("Query 3 results:")
        for row in result3.fetchall():
            print(row)

        print(f"\n---- Q3: EXPLAIN ----")
        explain_sql = "EXPLAIN " + query3
        for row in conn.execute(text(explain_sql)):
            print(row)


def add_indexes(engine):
    with engine.connect() as conn:
        conn.execute(text("USE yumoyang;"))

        # Q1 index: speed up joins on BelongTo
        conn.execute(text("""
            CREATE INDEX idx_belongto_genre_show
            ON BelongTo (Genre_ID, Show_ID);
        """))

        # Q2 index 
        conn.execute(text("""
            CREATE INDEX idx_netflix_show_rating
            ON NetflixShow (Show_ID,Rating);
        """))

        # Q3 index (year)
        conn.execute(text("""
            CREATE INDEX idx_netflix_year_rating
            ON NetflixShow (Release_Year, Rating);
        """))

        conn.commit()
        print("Indexes created.")


def main():
    engine = connect()

    mysql_query_examples(engine)
    add_indexes(engine)
    print("\n\nAFTER INDEXING\n\n")
    mysql_query_examples(engine)

if __name__ == "__main__":
    main()
