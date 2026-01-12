# **IHRSAS – Intelligent Health Record & Symptom Analytics System**

IHRSAS is a backend-focused healthcare analytics project built using FastAPI, SQLAlchemy, and MySQL.
It models real-world clinical data (patients, visits, symptoms, conditions) and provides analytics and condition prediction based on symptom similarity and severity.

⚠️ This project is not a medical diagnostic system. It is an educational and analytical prototype.

## Key Highlights

Realistic healthcare database schema

Clean separation of models and schemas

RESTful APIs with FastAPI

Analytics endpoints (not just CRUD)

Explainable condition prediction logic (no black-box ML)

CSV-based data seeding

Features
Core Modules

Patient management

Visit tracking

Symptom catalog

Condition catalog

Visit–Symptom mapping with severity

Analytics

Most common symptoms across all visits

Complete patient visit history with symptoms & severity

Condition prediction based on:

Symptom overlap

Severity weighting

Normalized scoring

## 🛠 Tech Stack

Backend: FastAPI

ORM: SQLAlchemy

Database: MySQL

Validation: Pydantic

Server: Uvicorn

Data Seeding: CSV files

## 📂 Project Structure  
backend/  
├── main.py # FastAPI app & all endpoints  
├── db.py # DB engine & session  
├── models/ # SQLAlchemy models    
├── schemas.py # Pydantic schemas  
├── seed_data.py # CSV-based data loader  
└── data/ # CSV files  

### API Endpoints
Patients

POST /patients

GET /patients

GET /patients/{id}

Visits & Symptoms

POST /visits

POST /visit-symptoms

GET /visits/{patient_id}

### Analytics

GET /analytics/common-symptoms

GET /analytics/patient/{id}/history

POST /analytics/condition-prediction

### Condition Prediction (How it works)

User submits symptoms with severity (1–5)

Symptoms are normalized and matched against known conditions

Score is calculated using:

Symptom match ratio

Average severity

Scores are normalized and ranked

Top matching conditions are returned

## Sample Input
{  
"symptoms": [  
{ "symptom": "fever", "severity": 4 },  
{ "symptom": "cough", "severity": 3 }    
]  
}  

## Sample Output
{  
"predictions": [  
{ "condition": "Influenza (Flu)", "score": 1.0 },  
{ "condition": "Common Cold", "score": 0.62 }  
]  
}  
  
## Setup & Run

1. Clone repository
   git clone <repo-url>
   cd IHRSAS

2. Create virtual environment & install dependencies
   pip install -r requirements.txt

3. Configure MySQL

Update database credentials in db.py

4. Seed database
   python backend/seed_data.py

5. Run server
   uvicorn backend.main:app --reload

Open Swagger UI:

http://127.0.0.1:8000/docs

## **Future Enhancements**

Pandas-based trend analytics

Time-series visit analysis

Authentication & roles

Frontend dashboard

ML-based prediction engine

# Author

Babar Mohiudin Mir   
B.Tech CSE, IIIT Bhubaneswar    
Interested in Backend Systems, Analytics,AI/ML and Open Source  

### ⚠️ Disclaimer

This project is for educational purposes only and should not be used for real medical decision-making.
