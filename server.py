from fastapi import FastAPI

app = FastAPI(
    title="GPS Project",
    description="Consent-based location sharing",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "project": "GPS-Project",
        "status": "online"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}