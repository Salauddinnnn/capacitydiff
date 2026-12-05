from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/calculate")
def calculate():
    result = 0

    for number in range(1, 100001):
        result += number

    return {"result": result}
