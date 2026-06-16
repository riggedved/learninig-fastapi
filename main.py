from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def index():
    return {
        "data":{"name": "Ved" }
    }

@app.get("/about")
def about ():
    return {"data":{"details": "about page"}}

