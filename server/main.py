from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn
import sys
import os

# Add the parent directory to sys.path so we can import from existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager

# Initialize Database Manager
db_manager = DatabaseManager()

app = FastAPI(
    title="Divano API",
    description="Backend API for the Costume Rental Management System",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    """Dependency to get database session"""
    with db_manager.session_scope() as session:
        yield session


# Import and include routers
from server.routers import users

app.include_router(users.router, prefix="/api")


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Divano API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
