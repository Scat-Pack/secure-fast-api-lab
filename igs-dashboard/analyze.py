import pandas as pd 
from database import engine, CensusTract
from sqlalchemy.orm import sessionmaker

with sessionmaker(bind=engine)() as session:
    df = pd.read_sql(session.query(CensusTract).statement, engine)

print(df.columns.tolist())
print(df.head())
print(df.describe())

