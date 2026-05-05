import os
import mysql.connector
import urllib.parse

def get_db_connection():
    """Retorna una conexión a MySQL usando variables de entorno."""
    # Railway proporciona MYSQL_URL
    mysql_url = os.environ.get('MYSQL_URL')
    if mysql_url:
        parsed = urllib.parse.urlparse(mysql_url)
        config = {
            'host': parsed.hostname,
            'user': parsed.username,
            'password': parsed.password,
            'database': parsed.path[1:],
            'port': parsed.port or 3306
        }
        return mysql.connector.connect(**config)
    else:
        # Entorno local (desarrollo)
        config = {
            'host': os.environ.get('DB_HOST', 'localhost'),
            'user': os.environ.get('DB_USER', 'root'),
            'password': os.environ.get('DB_PASSWORD', ''),
            'database': os.environ.get('DB_NAME', 'walmart_db')
        }
        return mysql.connector.connect(**config)