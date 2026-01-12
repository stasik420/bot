from sqlalchemy import Column, Integer, String, BigInteger
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    telegam_id = Column(BigInteger, unique=True, nullable=False)
    username = Column(String)
    full_name = Column(String)