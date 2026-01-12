from pydantic import BaseModel, Field
from typing import Optional, List, Annotated
from datetime import datetime


class PatientBase(BaseModel):
    age: int
    gender: str
    anon_id: str

    class config:
        orm_mode = True


class PatientCreate(PatientBase):
    patient_id: int

    class config:
        orm_mode = True


class SymptomBase(BaseModel):
    symptom_name: str

    class config:
        orm_mode = True


class SymptomCreate(SymptomBase):
    symptom_id: int

    class config:
        orm_mode = True


class ConditionBase(BaseModel):
    condition_name: str
    typical_symptoms: str

    class config:
        orm_mode = True


class ConditionCreate(ConditionBase):
    condition_id: int

    class config:
        orm_mode = True


class Visit(BaseModel):
    patient_id: int
    visit_date: datetime
    clinician: str
    diagnosis: str

    class config:
        orm_mode = True


class VisitCreate(Visit):
    visit_id: int

    class config:
        orm_mode = True


class VSBase(BaseModel):
    visit_id: int
    symptom_id: int
    severity: Annotated[int, Field(ge=0, le=5)]

    class config:
        orm_mode = True


class VSCreate(VSBase):
    id: int

    class config:
        orm_mode = True


class SymptomInput(BaseModel):
    symptom: str
    severity: Annotated[int, Field(ge=0, le=5)]


class ConditionPredictionRequest(BaseModel):
    symptoms: list[SymptomInput]
