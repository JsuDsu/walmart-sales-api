import pandas as pd
import mysql.connector
import urllib.parse

# Pega aquí el valor de MYSQL_PUBLIC_URL que copiaste de Railway
MYSQL_PUBLIC_URL = "mysql://root:EykMOcHLUCkIolTpLzrUfzJfMUGSoTDe@trolley.proxy.rlwy.net:37711/railway"

def import_data():
    X = pd.read_csv("data/X_train.csv")
    y = pd.read_csv("data/y_train.csv").squeeze()
    df = X.copy()
    df['log_Weekly_Sales'] = y

    parsed = urllib.parse.urlparse(MYSQL_PUBLIC_URL)
    config = {
        'host': parsed.hostname,
        'user': parsed.username,
        'password': parsed.password,
        'database': parsed.path[1:],
        'port': parsed.port or 3306
    }

    conn = mysql.connector.connect(**config)
    cursor = conn.cursor()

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
    cursor.close()
    conn.close()

if __name__ == "__main__":
    import_data()