from fastapi import FastAPI, Depends, status, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
import models
import schemas
from db import Base, engine, SessionLocal
from typing import List
import pandas as pd

app = FastAPI()


Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# PATIENTS


@app.post('/patients/', response_model=schemas.PatientBase, tags=['post blog'])
def create_patient(request: schemas.PatientCreate, db: SessionLocal = Depends(get_db)):
    new_user = models.Patient(
        age=request.age, gender=request.gender, anon_id=request.anon_id)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.get('/patients/{id}', response_model=schemas.PatientBase, tags=['get blog'])
def show_patients(id: int, db: SessionLocal = Depends(get_db)):
    user = db.query(models.Patient).filter(
        models.Patient.patient_id == id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"user with id {id} was not found")
    return user


# VISITS

@app.post('/visits/', response_model=schemas.Visit, tags=['post blog'])
def create_visits(request: schemas.Visit, db: SessionLocal = Depends(get_db)):
    new_user = models.Visit(patient_id=request.patient_id,
                            visit_date=request.visit_date, clinician=request.clinician, diagnosis=request.diagnosis)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.get('/visits/{id}', response_model=List[schemas.Visit], tags=['get blog'])
def show_visits(id: int, db: SessionLocal = Depends(get_db)):
    user = db.query(models.Visit).filter(models.Visit.patient_id == id).all()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="patient not visited before")
    return user


# SYMPTOMS


@app.post('/symptoms/', response_model=schemas.SymptomBase, tags=['post blog'])
def create_symptoms(request: schemas.SymptomBase, db: Session = Depends(get_db)):
    new_user = models.Symptom(symptom_name=request.symptom_name)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.get('/symptoms/{id}', response_model=schemas.SymptomBase, tags=['get blog'])
def show_symptoms(id: int, db: SessionLocal = Depends(get_db)):
    user = db.query(models.Symptom).filter(
        models.Symptom.symptom_id == id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    return user

# CONDITIONS


@app.post('/conditions/', response_model=schemas.ConditionBase, tags=['post blog'])
def create_conditions(request: schemas.ConditionBase, db: Session = Depends(get_db)):
    new_user = models.Condition(
        condition_name=request.condition_name, typical_symptoms=request.typical_symptoms)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.get('/conditions/{id}', response_model=schemas.ConditionBase, tags=['get blog'])
def show_conditions(id: int, db: SessionLocal = Depends(get_db)):
    user = db.query(models.Condition).filter(
        models.Condition.condition_id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="no condition found")
    return user


# ALL

@app.get('/patients/', response_model=List[schemas.PatientBase], tags=['get_all blog'])
def show_patients(db: SessionLocal = Depends(get_db)):
    user = db.query(models.Patient).all()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"user was not found")
    return user


@app.get('/visits/', response_model=List[schemas.Visit], tags=['get_all blog'])
def show_visits(db: SessionLocal = Depends(get_db)):
    user = db.query(models.Visit).all()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="patient not visited before")
    return user


@app.get('/symptoms/', response_model=List[schemas.SymptomBase], tags=['get_all blog'])
def show_symptoms(db: SessionLocal = Depends(get_db)):
    user = db.query(models.Symptom).all()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    return user


@app.get('/conditions/', response_model=List[schemas.ConditionBase], tags=['get_all blog'])
def show_conditions(db: SessionLocal = Depends(get_db)):
    user = db.query(models.Condition).all()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="no condition found")
    return user


# visitsymtoms

@app.post('/visit-symptoms/', response_model=schemas.VSBase, tags=['post blog'])
def create_VS(request: schemas.VSBase, db: Session = Depends(get_db)):

    db_visit = db.query(models.Visit).filter(
        models.Visit.visit_id == request.visit_id).first()
    if not db_visit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="visit not found")

    db_symptom = db.query(models.Symptom).filter(
        models.Symptom.symptom_id == request.symptom_id).first()
    if not db_symptom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="symptom not found")

    existing_user = db.query(models.Visit_symptom).filter(
        models.Visit_symptom.visit_id == request.visit_id, models.Visit_symptom.symptom_id == request.symptom_id).first()

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="duplicate values are not allowed")

    post_user = models.Visit_symptom(
        visit_id=request.visit_id,  symptom_id=request.symptom_id, severity=request.severity)
    db.add(post_user)
    db.commit()
    db.refresh(post_user)
    return post_user

# Analytics


@app.get('/analytics/common-symptoms', tags=['analytics'])
def show_analytics(db: Session = Depends(get_db)):
    result = db.query(models.Symptom.symptom_id, models.Symptom.symptom_name, func.count(models.Visit_symptom.symptom_id).label("count")).join(models.Visit_symptom, models.Symptom.symptom_id ==
                                                                                                                                               models.Visit_symptom.symptom_id).group_by(models.Symptom.symptom_id, models.Symptom.symptom_name).order_by(func.count(models.Visit_symptom.symptom_id).desc()).all()

    analytics_data = [
        {"symptom": r[1], "count": r[2]} for r in result
    ]

    return analytics_data

# patient history


@app.get('/analytics/patient/{id}/history', tags=['analytics'])
def show_history(id: int, db: Session = Depends(get_db)):
    patient_qry = db.query(models.Patient).filter(
        models.Patient.patient_id == id).first()
    if not patient_qry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="patient with patient_id {id} was not found in system")

    visit_qry = db.query(models.Visit).filter(
        models.Visit.patient_id == id).all()
    if not visit_qry:
        return {"patient": patient_qry, "history": [], "message": "Patient has no prior visits"}

    history_report = []
    for vst in visit_qry:
        symptoms = db.query(models.Visit_symptom.severity, models.Symptom.symptom_name).join(
            models.Visit_symptom,  models.Symptom.symptom_id == models.Visit_symptom.symptom_id).filter(models.Visit_symptom.visit_id == vst.visit_id).all()

        visit_data = {
            "visit_id": vst.visit_id,
            "date": vst.visit_date,
            "clinician": vst.clinician,
            "diagnosis": vst.diagnosis,
            "symptoms": [{"severity": s[0], "name": s[1]} for s in symptoms]
        }
        history_report.append(visit_data)

    return {
        "patient_id": patient_qry.patient_id,
        "age": patient_qry.age,
        "gender": patient_qry.gender,
        "anon_id": patient_qry.anon_id,
        "visits": history_report
    }


# condition-prediction

@app.post('/analytics/condition-prediction/', tags=['analytics'])
def condition_prediction(request: schemas.ConditionPredictionRequest, db: Session = Depends(get_db)):

    input_map = {item.symptom.lower().strip(
    ): item.severity for item in request.symptoms}

    user_symptoms_names = set(input_map.keys())
    db_conditions = db.query(models.Condition).all()

    predictions = []
    for cdn in db_conditions:
        typical_symp = [s.strip().lower()
                        for s in cdn.typical_symptoms.split(",")]  # input

        matched_symptoms = user_symptoms_names.intersection(typical_symp)
        match_ratio = len(matched_symptoms) / \
            len(typical_symp) if typical_symp else 0

        if not matched_symptoms:
            continue
        total_severity = sum(input_map[s] for s in matched_symptoms)
        avg_severity = total_severity/len(matched_symptoms)
        severity_factor = avg_severity/5
        raw_score = match_ratio*severity_factor

        predictions.append({
            "condition": cdn.condition_name,
            "raw_score": round(raw_score, 4)
        })
    if not predictions:
        return {"message": "No matching conditions found", "predictions": []}
    max_raw_score = max(p['raw_score'] for p in predictions)

    for p in predictions:
        p['score'] = round(
            p['raw_score']/max_raw_score, 2) if max_raw_score > 0 else 0
    predictions = sorted(
        predictions, key=lambda x: x['score'], reverse=True)
    return {
        "predictions": predictions
    }
