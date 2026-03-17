############################################################
# DATABASE CONNECTOR - MULTI SGBD
############################################################

import pandas as pd

############################################################
# DRIVERS
############################################################

# SQL Server
import pyodbc

# PostgreSQL
import psycopg2

# MySQL
import mysql.connector

############################################################
# CONFIGURATION
############################################################

class DBConfig:

    DB_TYPE = "sqlserver"  # sqlserver | postgres | mysql

    HOST = "localhost"
    PORT = {
        "sqlserver": 1433,
        "postgres": 5432,
        "mysql": 3306
    }

    DATABASE = "testdb"
    USER = "root"
    PASSWORD = "password"

############################################################
# CONNECTOR CLASS
############################################################

class DatabaseConnector:

    def __init__(self, config: DBConfig):

        self.config = config
        self.connection = None

    ########################################################
    # CONNECTION
    ########################################################

    def connect(self):

        db_type = self.config.DB_TYPE

        if db_type == "sqlserver":
            self.connection = pyodbc.connect(
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={self.config.HOST},{self.config.PORT['sqlserver']};"
                f"DATABASE={self.config.DATABASE};"
                f"UID={self.config.USER};"
                f"PWD={self.config.PASSWORD}"
            )

        elif db_type == "postgres":
            self.connection = psycopg2.connect(
                host=self.config.HOST,
                port=self.config.PORT['postgres'],
                database=self.config.DATABASE,
                user=self.config.USER,
                password=self.config.PASSWORD
            )

        elif db_type == "mysql":
            self.connection = mysql.connector.connect(
                host=self.config.HOST,
                port=self.config.PORT['mysql'],
                database=self.config.DATABASE,
                user=self.config.USER,
                password=self.config.PASSWORD
            )

        else:
            raise Exception("Unsupported DB type")

        print(f"[OK] Connected to {db_type}")

    ########################################################
    # QUERY EXECUTION
    ########################################################

    def execute_query(self, query):

        if self.connection is None:
            raise Exception("Not connected")

        df = pd.read_sql(query, self.connection)

        return df

    ########################################################
    # INSERT DATAFRAME
    ########################################################

    def insert_dataframe(self, df, table_name):

        cursor = self.connection.cursor()

        for i, row in df.iterrows():

            placeholders = ",".join(["%s"] * len(row))
            columns = ",".join(df.columns)

            query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

            cursor.execute(query, tuple(row))

        self.connection.commit()

        print("[OK] Data inserted")

    ########################################################
    # CLOSE CONNECTION
    ########################################################

    def close(self):

        if self.connection:
            self.connection.close()
            print("[OK] Connection closed")

############################################################
# ADVANCED: AUTO TABLE DISCOVERY
############################################################

class SchemaExplorer:

    def __init__(self, connector: DatabaseConnector):

        self.connector = connector

    def list_tables(self):

        db_type = self.connector.config.DB_TYPE

        if db_type == "sqlserver":
            query = "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES"

        elif db_type == "postgres":
            query = "SELECT tablename FROM pg_tables WHERE schemaname='public'"

        elif db_type == "mysql":
            query = "SHOW TABLES"

        df = self.connector.execute_query(query)

        print(df)

        return df

    def describe_table(self, table_name):

        db_type = self.connector.config.DB_TYPE

        if db_type == "sqlserver":
            query = f"""
            SELECT COLUMN_NAME, DATA_TYPE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = '{table_name}'
            """

        elif db_type == "postgres":
            query = f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = '{table_name}'
            """

        elif db_type == "mysql":
            query = f"DESCRIBE {table_name}"

        df = self.connector.execute_query(query)

        print(df)

        return df

############################################################
# AUTO ANALYSIS FROM DATABASE
############################################################

class DatabaseAnalyzer:

    def __init__(self, connector):

        self.connector = connector

    def analyze_table(self, table_name):

        print(f"[INFO] Analyzing {table_name}")

        df = self.connector.execute_query(f"SELECT * FROM {table_name}")

        print(df.head())
        print(df.describe())

        # Correlation
        print(df.corr(numeric_only=True))

        return df

############################################################
# MAIN TEST
############################################################

if __name__ == "__main__":

    config = DBConfig()

    db = DatabaseConnector(config)
    db.connect()

    explorer = SchemaExplorer(db)
    tables = explorer.list_tables()

    # Analyse automatique de la première table
    first_table = tables.iloc[0][0]

    analyzer = DatabaseAnalyzer(db)
    df = analyzer.analyze_table(first_table)

    db.close()

############################################################
# END SCRIPT
############################################################
