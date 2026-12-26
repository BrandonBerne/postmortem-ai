import os
from fastapi import FastAPI, Request, HTTPException
from typing import List
from src.db import Database

app = FastAPI(title="Postmortem AI API")
db = Database()

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/postmortem")
async def create_postmortem(request: Request):
    data = await request.json()
    content = data.get("content")
    if not content:
        raise HTTPException(status_code=400, detail="Missing 'content' in request body")

    # In a real app, we'd call the generator here.
    # For MVP, we just save what we get.
    db.save_report("api_postmortem", "API Uploaded Report", content)
    return {"message": "Report received and saved"}

@app.get("/history")
async def get_history():
    return db.get_history()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
