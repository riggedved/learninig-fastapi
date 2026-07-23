from fastapi import FastAPI, Path, HTTPException, Query
import json
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Optional

app = FastAPI()

class Patient(BaseModel):
    patientid:Annotated[str, Field(..., description="Patient ID", example="P001")]
    name: Annotated[str, Field(..., description="Patient Name", example="John Doe")]
    city: Annotated[str, Field(..., description="City", example="New York")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age", example=30)]
    gender: Annotated[str, Field(..., description="Gender", example="Male")]
    height: Annotated[float, Field(..., gt=0, description="Height in mts", example=1.755)]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kg", example=70.0)]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2),2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 25:
            return "Normal"
        elif 25 <= self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"
        

class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=120)]
    gender: Annotated[Optional[str], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]

def load_data():
    with open("patients.json", "r") as f:
        data = json.load(f)
    return data

def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f)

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

@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()
    if patient.patientid in data:
        raise HTTPException(status_code=400, detail="Patient already exists")
    data[patient.patientid] = patient.model_dump(exclude={"patientid"})
    save_data(data)

    return JSONResponse(content={"message": "Patient created successfully"}, status_code=201)


@app.put("/update/{patientid}")
def update_patient(patientid: str, patient_update: PatientUpdate):
    data = load_data()
    
    if patientid not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    existing_patient_info = data[patientid]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        existing_patient_info[key] = value

    existing_patient_info["patientid"] = patientid
    patient_pydantic_object = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_object.model_dump()

    data[patientid] = existing_patient_info

    save_data(data)
    
    return JSONResponse(content={"message": "Patient updated successfully"}, status_code=200)


@app.delete("/delete/{patientid}")
def delete_patient(patientid: str = Path(..., description="Enter the patient ID of the patient to delete", example="P001")):
    data = load_data()
    if patientid not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
        
    del data[patientid]
    save_data(data)
        
    return JSONResponse(content={"message": "Patient deleted successfully"}, status_code=200)