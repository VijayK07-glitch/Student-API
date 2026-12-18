from sqlalchemy import Column, Integer, String
from database.connection import Base


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    department_name = Column(String, nullable=False)
    department_head = Column(String, nullable=False)
    location = Column(String, nullable=False)