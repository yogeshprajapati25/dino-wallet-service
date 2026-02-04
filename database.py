import mysql.connector
import os

def get_db_connection():
    # This checks if we are running inside Docker or locally
    # Docker uses 'db', your PC uses 'localhost'
    host = os.getenv('DB_HOST', 'localhost')
    
    return mysql.connector.connect(
        host=host,
        user="root",
        password="yogesh@123",
        database="wallet_db",
        auth_plugin='mysql_native_password'
    )