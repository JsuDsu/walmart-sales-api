import pandas as pd
import mysql.connector
from mysql.connector import Error

# Configuración de conexión (ajusta si tu contraseña es diferente)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # En XAMPP por defecto es vacío
    'database': 'walmart_db'
}

def create_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales_training (
            id INT AUTO_INCREMENT PRIMARY KEY,
            Store_Avg_Sales FLOAT,
            Store_Size_Tier_Enc INT,
            Week INT,
            Month INT,
            Year INT,
            Is_EndOfYear INT,
            Holiday_Flag INT,
            Temperature FLOAT,
            CPI FLOAT,
            Unemployment FLOAT,
            log_Weekly_Sales FLOAT
        )
    """)

def import_data():
    # Leer CSVs
    X = pd.read_csv("data/X_train.csv")
    y = pd.read_csv("data/y_train.csv").squeeze()
    
    # Unir en un solo DataFrame
    df = X.copy()
    df['log_Weekly_Sales'] = y
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Crear tabla
        create_table(cursor)
        
        # Insertar filas
        insert_sql = """
            INSERT INTO sales_training 
            (Store_Avg_Sales, Store_Size_Tier_Enc, Week, Month, Year, Is_EndOfYear, 
             Holiday_Flag, Temperature, CPI, Unemployment, log_Weekly_Sales)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for _, row in df.iterrows():
            cursor.execute(insert_sql, tuple(row))
        
        conn.commit()
        print(f"✅ {len(df)} registros importados correctamente.")
        
    except Error as e:
        print(f"❌ Error: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    import_data()