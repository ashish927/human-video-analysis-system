from fastapi import FastAPI

from src.api.resource.video import video
from src.scheduler import background_scheduler

app = FastAPI()

app.include_router(video)


@app.on_event("startup")
async def startup_event():
    background_scheduler.start()


@app.get("/health")
async def root():
    return {"message": "Human Video Analysis service is running...."}
