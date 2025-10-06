from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import create_tables
from api.schema_controller import router as schema_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_tables()
    yield
    # Shutdown (if needed)

app = FastAPI(title="OpenAPI Schema Service", version="1.0.0", lifespan=lifespan)

app.include_router(schema_router)



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)