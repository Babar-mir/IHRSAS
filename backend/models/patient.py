from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class Patient(Base):
    __tablename__ = 'patients'
    patient_id = Column(Integer, primary_key=True, index=True)
    anon_id = Column(String(64), nullable=False, unique=True)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)

    visits = relationship("Visit", back_populates="patient")
