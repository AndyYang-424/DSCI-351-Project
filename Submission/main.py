from data_cleaning import main as cleaning_main
from python_sql_creation import main as sql_main
from python_sql_query import main as query_main
def main():
    # merge CSVs + clean data
    cleaning_main()

    # create tables + populate database
    sql_main()

    # run SQL queries / analysis
    query_main()



if __name__ == "__main__":
    main()

