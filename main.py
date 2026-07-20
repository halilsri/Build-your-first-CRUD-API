from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

myapi = { "name": "Task API",
          "version": "1.0", 
          "endpoints": ["/tasks"] 
        }


@app.get("/get-api")
async def get_api():
    return myapi

health = {
    "status": "ok"
}

@app.get("/health")
async def get_health():
    return health