from sqlalchemy.orm import sessionmaker
from database import engine, CensusTract

with sessionmaker(bind=engine)() as session:
    print([r.census_tract for r in session.query(CensusTract).all()])