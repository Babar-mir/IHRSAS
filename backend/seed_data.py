

import csv
import os
from datetime import datetime, date
from typing import Optional

from db import SessionLocal, engine, Base
import models


from models.patient import Patient
from models.visit import Visit
from models.symptom import Symptom
from models.condition import Condition
from models.visit_symptom import Visit_symptom

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def load_csv(path):
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows


def _choose_attr(obj_cls, candidates):
    """Return first attribute name found on obj_cls from candidates list, else None."""
    for c in candidates:
        if hasattr(obj_cls, c):
            return c
    return None


def parse_date_str(s: Optional[str]) -> Optional[date]:
    if not s:
        return None
    s = s.strip()
    # Try DD-MM-YYYY then YYYY-MM-DD then other common patterns
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            continue
    # As last resort try to parse with datetime.fromisoformat
    try:
        return datetime.fromisoformat(s).date()
    except Exception:
        return None


def seed_symptoms(session):
    path = os.path.join(DATA_DIR, "symptoms.csv")
    if not os.path.exists(path):
        print("symptoms.csv not found, skipping symptoms seed.")
        return

    rows = load_csv(path)
    # detect name column on Symptom model
    name_attr = _choose_attr(
        Symptom, ["name", "symptom_name", "symptoms_name"])
    if not name_attr:
        # fallback to first Column-like attribute (best-effort)
        print("Warning: Could not auto-detect symptom name attribute on model. Please check model.")
        return

    added = 0
    for r in rows:
        # try common header keys
        name = r.get("name") or r.get("symptom_name") or r.get("symptoms_name")
        if not name:
            # try any other column present
            # pick first non-empty value
            for v in r.values():
                if v:
                    name = v
                    break
        if not name:
            continue
        # check existing
        qfilter = {name_attr: name}
        existing = session.query(Symptom).filter(
            getattr(Symptom, name_attr) == name).first()
        if not existing:
            kwargs = {name_attr: name}
            s = Symptom(**kwargs)
            session.add(s)
            added += 1
    session.commit()
    print(f"Seeded {len(rows)} symptoms (new inserted: {added}).")


def seed_conditions(session):
    path = os.path.join(DATA_DIR, "conditions.csv")
    if not os.path.exists(path):
        print("conditions.csv not found, skipping conditions seed.")
        return

    rows = load_csv(path)
    # detect attrs
    name_attr = _choose_attr(Condition, ["name", "condition_name"])
    typical_attr = _choose_attr(
        Condition, ["typical_symptoms", "typical", "symptoms_list"])
    if not name_attr:
        print("Warning: Could not auto-detect condition name attribute on model. Please check model.")
        return
    if not typical_attr:
        # fallback to store in a 'typical_symptoms' key if possible
        typical_attr = "typical_symptoms"

    added = 0
    for r in rows:
        name = r.get("name") or r.get("condition_name")
        typical = r.get("typical_symptoms") or r.get(
            "typical") or r.get("symptoms")
        if not name:
            continue
        existing = session.query(Condition).filter(
            getattr(Condition, name_attr) == name).first()
        if not existing:
            kwargs = {name_attr: name, typical_attr: (typical or "")}
            c = Condition(**kwargs)
            session.add(c)
            added += 1
    session.commit()
    print(f"Seeded {len(rows)} conditions (new inserted: {added}).")


def seed_patients(session):
    path = os.path.join(DATA_DIR, "patients.csv")
    if not os.path.exists(path):
        print("patients.csv not found, skipping patients seed.")
        return
    rows = load_csv(path)

    anon_attr = _choose_attr(
        Patient, ["anon_id", "anonid", "identifier", "anon"])
    age_attr = _choose_attr(Patient, ["age_small", "age", "age_years"])
    gender_attr = _choose_attr(Patient, ["gender", "sex"])

    if not anon_attr:
        print("Warning: Could not detect anon_id column on Patient model. Please check.")
        return

    added = 0
    for r in rows:
        anon = r.get("anon_id") or r.get("anonId") or r.get("anon")
        age = r.get("age_small") or r.get("age") or r.get("age_years")
        gender = r.get("gender") or r.get("sex") or None
        if not anon:
            continue
        # check existing
        existing = session.query(Patient).filter(
            getattr(Patient, anon_attr) == anon).first()
        if not existing:
            kwargs = {anon_attr: anon}
            if age_attr and age:
                try:
                    kwargs[age_attr] = int(age)
                except Exception:
                    kwargs[age_attr] = None
            if gender_attr and gender:
                kwargs[gender_attr] = gender
            p = Patient(**kwargs)
            session.add(p)
            added += 1
    session.commit()
    print(f"Seeded {len(rows)} patients (new inserted: {added}).")


def seed_visits(session):
    path = os.path.join(DATA_DIR, "visits.csv")
    if not os.path.exists(path):
        print("visits.csv not found, skipping visits seed.")
        return
    rows = load_csv(path)

    # detect common visit model attrs
    pid_attr = _choose_attr(Visit, ["patient_id", "patient"])
    date_attr = _choose_attr(Visit, ["visit_date", "date", "visitdate"])
    clinician_attr = _choose_attr(Visit, ["clinician", "doctor"])
    notes_attr = _choose_attr(Visit, ["notes", "note"])
    diagnosis_attr = _choose_attr(Visit, ["diagnosis", "diag", "Diagnosis"])

    added = 0
    for r in rows:
        pid = r.get("patient_id") or r.get("patient")
        raw_date = r.get("visit_date") or r.get("visitDate") or r.get("date")
        clinician = r.get("clinician") or r.get("doctor") or ""
        notes = r.get("notes") or ""
        diagnosis = r.get("diagnosis") or r.get("Diagnosis") or ""

        if not pid:
            continue
        # parse date
        vdate = parse_date_str(raw_date) if raw_date else None

        # build filter to check existing row
        filters = [getattr(Visit, pid_attr) == int(pid)]
        if date_attr and vdate:
            filters.append(getattr(Visit, date_attr) == vdate)
        if clinician_attr:
            filters.append(getattr(Visit, clinician_attr) == clinician)

        existing = session.query(Visit).filter(*filters).first()
        if not existing:
            kwargs = {}
            kwargs[pid_attr] = int(pid)
            if date_attr:
                kwargs[date_attr] = vdate
            if clinician_attr:
                kwargs[clinician_attr] = clinician
            if notes_attr:
                kwargs[notes_attr] = notes
            if diagnosis_attr:
                kwargs[diagnosis_attr] = diagnosis
            v = Visit(**kwargs)
            session.add(v)
            added += 1
    session.commit()
    print(f"Seeded {len(rows)} visits (new inserted: {added}).")


def seed_visit_symptoms(session):
    path = os.path.join(DATA_DIR, "visit_symptoms.csv")
    if not os.path.exists(path):
        print("visit_symptoms.csv not found, skipping visit_symptoms seed.")
        return
    rows = load_csv(path)

    vid_attr = _choose_attr(Visit_symptom, ["visit_id", "visit"])
    sid_attr = _choose_attr(Visit_symptom, ["symptom_id", "symptoms_id"])
    severity_attr = _choose_attr(Visit_symptom, ["severity", "sev", "score"])

    added = 0
    for r in rows:
        vid = r.get("visit_id") or r.get("visit")
        sid = r.get("symptom_id") or r.get("symptom")
        severity = r.get("severity") or r.get("sev") or 0
        if not vid or not sid:
            continue
        # avoid duplicates
        existing = session.query(Visit_symptom).filter(
            getattr(Visit_symptom, vid_attr) == int(vid),
            getattr(Visit_symptom, sid_attr) == int(sid)
        ).first()
        if not existing:
            kwargs = {vid_attr: int(vid), sid_attr: int(sid)}
            if severity_attr:
                try:
                    kwargs[severity_attr] = int(severity)
                except Exception:
                    kwargs[severity_attr] = 0
            vs = Visit_symptom(**kwargs)
            session.add(vs)
            added += 1
    session.commit()
    print(f"Seeded {len(rows)} visit_symptoms (new inserted: {added}).")


def main():
    # ensure tables exist (dev)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_symptoms(session)
        seed_conditions(session)
        seed_patients(session)
        seed_visits(session)
        seed_visit_symptoms(session)
    print("Seeding complete.")


if __name__ == "__main__":
    main()
