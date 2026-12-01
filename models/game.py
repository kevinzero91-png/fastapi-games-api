from bd.database import Base
from sqlalchemy import Column, Integer, String, Float

class Game(Base):
    __tablename__ = 'games'
    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(String)
    release_year = Column(Integer)
    rating = Column(Float)
    genre = Column(String)
    platform = Column(String)
    image_url = Column(String)