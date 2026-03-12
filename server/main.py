from fastapi import FastAPI
import uvicorn
import sys
import os

# Add the parent directory to sys.path so we can import from existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.middlewares import setup_cors

app = FastAPI(
    title="Divano API",
    description="Backend API for the Costume Rental Management System",
    version="2.0.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)

# Enable CORS
setup_cors(app)

# Import and include routers
from server.routers import users, clients, reservations

app.include_router(users.router, prefix="/api/v1")
app.include_router(clients.router, prefix="/api/v1")
app.include_router(reservations.router, prefix="/api/v1")


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Divano API is running"}


@app.get("/api/v1/health")
@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
