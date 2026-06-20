# =========================================================
# Database Connection Module
# Autonomous AI DBA Operations Platform
# Supports: pyodbc (ODBC Driver 17), pymssql fallback
# =========================================================

import os
from dotenv import load_dotenv

load_dotenv()

server = os.getenv("DB_SERVER", "localhost")
database = os.getenv("DB_DATABASE", "AdventureWorks2019")
username = os.getenv("DB_USERNAME", "")
password = os.getenv("DB_PASSWORD", "")

# =========================================================
# GRACEFUL DRIVER DETECTION
# =========================================================

_pyodbc_available = False
_pymssql_available = False

try:
    import pyodbc
    _pyodbc_available = True
except (ImportError, OSError):
    pass

try:
    import pymssql
    _pymssql_available = True
except (ImportError, OSError):
    pass


# =========================================================
# CONNECTION FACTORY
# =========================================================

def get_sql_connection():
    """
    Return a database connection using available driver.
    Returns None if no connection can be established.
    """
    if not server or server == "localhost":
        return None  # No DB configured

    # Try pyodbc first
    if _pyodbc_available:
        try:
            conn = pyodbc.connect(
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"UID={username};"
                f"PWD={password};"
                f"TrustServerCertificate=yes;"
                f"Encrypt=yes;"
                f"Connection Timeout=30;"
            )
            return conn
        except Exception as e:
            print(f"pyodbc connection failed: {e}")

    # Fallback to pymssql
    if _pymssql_available:
        try:
            conn = pymssql.connect(
                server=server,
                user=username,
                password=password,
                database=database,
            )
            return conn
        except Exception as e:
            print(f"pymssql connection failed: {e}")

    return None


def test_connection() -> dict:
    """Test database connectivity and return status."""
    conn = get_sql_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT DB_NAME(), @@VERSION")
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return {
                "connected": True,
                "database": row[0] if row else database,
                "driver": "pyodbc" if _pyodbc_available else "pymssql",
            }
        except Exception as e:
            return {"connected": False, "error": str(e)}
    return {
        "connected": False,
        "error": "No database driver available or no connection string configured",
        "pyodbc_available": _pyodbc_available,
        "pymssql_available": _pymssql_available,
    }


if __name__ == "__main__":
    print("\nTesting SQL Connection...")
    result = test_connection()
    print(result)
