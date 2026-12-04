
from fastapi import FastAPI

app = FastAPI(title="CapacityDiff Candidate")


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/calculate")
def calculate():
    n = 100_000

    result = 0

    for number in range(1, n + 1):
        result += number

    return {"result": result}
