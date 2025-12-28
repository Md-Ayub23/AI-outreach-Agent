from fastapi import FastAPI

app = FastAPI(title="AI Outreach Agent")

@app.get("/")
def health():
    return {"status": "Outreach Agent is alive"}
