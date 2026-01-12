from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class Symptom(Base):
    __tablename__ = 'symptoms'
    symptom_id = Column(Integer, primary_key=True, index=True)
    symptom_name = Column(String(100), nullable=False)

    VisitSymptoms = relationship(
        'Visit_symptom', back_populates='symptom')
