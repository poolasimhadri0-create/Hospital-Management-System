import os
import urllib.parse
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Simhadri#2005")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "hospital_db")

engine = None

# If a remote database host (e.g. AWS RDS) is configured, try connecting to it
if DB_HOST and DB_HOST != "localhost":
    try:
        encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
        mysql_url = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        temp_engine = create_engine(mysql_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
        conn = temp_engine.connect()
        conn.close()
        engine = temp_engine
        print(f"✅ Successfully connected to MySQL RDS at {DB_HOST}!")
    except Exception as e:
        print(f"⚠️ Could not connect to configured MySQL on {DB_HOST}: {e}")

# If no remote host or remote connection failed, test localhost MySQL
if engine is None and DB_HOST == "localhost":
    try:
        encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
        mysql_url = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        temp_engine = create_engine(mysql_url, pool_pre_ping=True, connect_args={"connect_timeout": 2})
        conn = temp_engine.connect()
        conn.close()
        engine = temp_engine
        print("✅ Successfully connected to local MySQL database!")
    except Exception as e:
        print(f"ℹ️ Local MySQL not available on localhost: {e}")

# If MySQL is not reachable, seamlessly fallback to SQLite so the app never throws 500 or connection errors
if engine is None:
    db_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hospital.db")
    print(f"📦 Active database engine: SQLite ({db_file})")
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
