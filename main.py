from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
def index():
    return {
        "data":{"name": "Ved" }
    }

@app.get("/about")
def about ():
    return {"data":{"details": "about page"}}

class Blog(BaseModel):
    title: str
    body: str

@app.post("/blog")
def create_blog(request: Blog):
    return {"data": {"title": request.title, "body": request.body}}
