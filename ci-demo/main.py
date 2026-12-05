from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/calculate")
def calculate():
    n = 100000
    result = n * (n + 1) // 2
    return {"result": result}
