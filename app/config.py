from os import getenv

from dotenv import load_dotenv
from sqlalchemy.engine import URL


load_dotenv()

MONGODB_URI = getenv("MONGODB_URI") or "mongodb://localhost:27017"
MONGODB_DB_NAME = getenv("MONGODB_DB_NAME", "netpulse_db")
DEVICES_COLLECTION = getenv("DEVICES_COLLECTION", "devices")
ALERTS_COLLECTION = getenv("ALERTS_COLLECTION", "alerts")

MYSQL_HOST = getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(getenv("MYSQL_PORT", "3306"))
MYSQL_DB = getenv("MYSQL_DB", "netpulse_db")
MYSQL_USER = getenv("MYSQL_USER", "netpulse_user")
MYSQL_PASSWORD = getenv("MYSQL_PASSWORD", "change_me")

STORAGE_BACKEND = getenv(
    "NETPULSE_STORAGE", getenv("NETPULSE_REPOSITORY", "memory")
).strip().lower()
if STORAGE_BACKEND == "mongodb":
    STORAGE_BACKEND = "mongo"
if STORAGE_BACKEND not in {"memory", "mysql", "mongo"}:
    raise ValueError("NETPULSE_STORAGE must be 'memory', 'mysql', or 'mongo'.")

DATABASE_URL = getenv("DATABASE_URL") or None
if DATABASE_URL is None and STORAGE_BACKEND == "mysql":
    DATABASE_URL = URL.create(
        drivername="mysql+pymysql",
        username=MYSQL_USER,
        password=MYSQL_PASSWORD,
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DB,
    ).render_as_string(hide_password=False)