from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class Vacancy(Base):
    __tablename__ = "vacancies"


    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    min_salary = Column(Integer)
    max_salary = Column(Integer)
    is_active = Column(Boolean, default=True)