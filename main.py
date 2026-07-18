from fastapi import FastAPI, Path, HTTPException, Query
import json
from pydantic import BaseModel

app = FastAPI()

def load_data():
    with open("patients.json", "r") as f:
        data = json.load(f)
    return data

@app.get("/")
def index():
    return {
        "data":{"name": "Ved" }
    }

@app.get("/about")
def about ():
    return {"data":{"details": "about page"}}

@app.get("/view")
def view():
    data = load_data()
    return data

@app.get("/view/{patientid}")
def view_patient(patientid: str = Path(..., description ="Enter the patient ID of the patient", example= "P001")):
    data=load_data();

    if patientid in data:
        return data[patientid]
    raise HTTPException(status_code=404, detail = "Patient not found")

@app.get("/sort")
def sort_patients(sort_by:str = Query(..., description="Sort on the basis of height, weight or bmi"), order:str = Query("asc", description = "sort in asc or desc order" )):
    
    valid_fields=["height", "weight", "bmi"]

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail = f"Invalid field, selec from {valid_fields}")

    if order not in ["asc","desc"]:
        raise HTTPException(status_code=400, detail = "Invalid field, select from asc or desc")

    data = load_data()

    if order=="desc":
        sort_order=True
    else: sort_order=False

    sorted_data = sorted(data.values(), key = lambda x:x.get(sort_by, 0), reverse=sort_order)

    return sorted_data