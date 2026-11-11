from typing import final
import pyodbc

@final
class DatabaseConnection:

    def create_connection(self,database:str,driver:str="{ODBC Driver 17 for SQL Server}",server:str=r".\SQLEXPRESS") -> pyodbc.Cursor:
        raw_connection = pyodbc.connect(f"Driver={driver};"
                                        f"Server={server};"
                                        f"Database={database};"
                                        "Trusted_Connection=Yes;",
                                        autocommit=True)
        cursor:pyodbc.Cursor = raw_connection.cursor()
        return cursor

    def execute_query(self,query:str,connection_object:pyodbc.Cursor):
        valid_keywords:list[str] = ["SELECT","UPDATE","DELETE","INSERT","ONION","CREATE","VALUES","*",";"]
        if not any(word in query for word in valid_keywords):
            raise TypeError("Query istenilen formatta değil!")

        connection_object.execute(query)
        connection_object.commit()
        return True

