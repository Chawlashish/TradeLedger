from fastapi import FastAPI

app = FastAPI(title="TradeLedger")


@app.get("/health")
def health():
    return {"status": "ok"}
