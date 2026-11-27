from os import getenv

from dotenv import load_dotenv
from sqlalchemy.engine import URL


load_dotenv()

MONGODB_URI = getenv("MONGODB_URI") or "mongodb://localhost:27017"
MONGODB_DB_NAME = getenv("MONGODB_DB_NAME", "netpulse_db")
DEVICES_COLLECTION = getenv("DEVICES_COLLECTION", "devices")
ALERTS_COLLECTION = getenv("ALERTS_COLLECTION", "alerts")

MYSQL_HOST = getenv("MYSQL_HOST") or getenv("DB_HOST")
MYSQL_PORT = int(getenv("MYSQL_PORT", getenv("DB_PORT", "3306")))
MYSQL_DB = getenv("MYSQL_DB", getenv("DB_NAME", "netpulse_db"))
MYSQL_USER = getenv("MYSQL_USER", getenv("DB_USER", "netpulse_user"))
MYSQL_PASSWORD = getenv("MYSQL_PASSWORD", getenv("DB_PASSWORD", ""))

DATABASE_URL = getenv("DATABASE_URL") or None
if DATABASE_URL is None and MYSQL_HOST:
    DATABASE_URL = URL.create(
        drivername="mysql+pymysql",
        username=MYSQL_USER,
        password=MYSQL_PASSWORD,
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DB,
    ).render_as_string(hide_password=False)