from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from db import Base


class Condition(Base):
    __tablename__ = 'conditions'
    condition_id = Column(Integer, primary_key=True, index=True)
    condition_name = Column(String(200), nullable=False)
    typical_symptoms = Column(Text(), nullable=False)
