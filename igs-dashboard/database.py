from sqlalchemy import create_engine, Column, Integer, Float, String, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import pandas as pd 
import nh3

Base = declarative_base()
engine = create_engine('sqlite:///igs_data.db')

class CensusTract(Base):
    __tablename__='census_tracts'
    id = Column(Integer, primary_key=True)
    census_tract=Column(String, unique=True)
    inclusion_score=Column(Float)
    growth_score=Column(Float)
    economy_score=Column(Float)
    community_score=Column(Float)

Base.metadata.create_all(engine)

def init_db():
    df = pd.read_csv('igs_data.csv', dtype={'census_tract': str}) #To get rid of the leading 0's
    with sessionmaker(bind=engine)() as session:
        existing_tracts = {row.census_tract for row in session.query(CensusTract.census_tract).all()}
        for _, row in df.iterrows():
            if row['census_tract'] not in existing_tracts:
                tract = CensusTract(
                    census_tract=nh3.clean(str(row["census_tract"])),
                    inclusion_score=row['inclusion_score'],
                    growth_score=row['growth_score'],
                    economy_score=row['economy_score'],
                    community_score=row['community_score']
                )
                session.add(tract)
        session.commit()

def get_db():
    db = sessionmaker(bind=engine)()
    try:
        yield db
    finally:
        db.close()


def insert_new_tracts(csv_path, engine):
    new_df = pd.read_csv(csv_path)

    with engine.connect() as conn:
        existing = {row[0] for row in conn.execute(text("SELECT census_tract FROM tracts"))}

    incoming = set(new_df["census_tract"])
    new_only = incoming - existing #sets the difference, not already in database.

    clean = (new_df[new_df["census_tract"].isin(new_only)].drop_duplicates(subset='census_tract')) #this duplicates within csv itself

    clean.to_sql('tracts', engine, if_exists='append', index=False)
    print(f'Inserted {len(clean)}, skipped {len(new_df) - len(clean)} duplicates')

if __name__ == '__main__':
    init_db()