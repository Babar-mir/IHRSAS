from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus

user = "root"
password = "Babar@123"
host = "localhost"
port = 3306
db = "ihrsas"
pwd_enc = quote_plus(password)

db_url = f"mysql+mysqlconnector://{user}:{pwd_enc}@{host}:{port}/{db}"

engine = create_engine(db_url, echo=True, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine,  autoflush=False)

Base = declarative_base()
