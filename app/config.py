from os import getenv

from dotenv import load_dotenv
from sqlalchemy.engine import URL


load_dotenv()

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