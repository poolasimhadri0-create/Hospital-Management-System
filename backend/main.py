import os
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from backend.database import engine, Base, get_db
from backend.routes import appointments, patients, doctors, auth
from backend import models

# Initialize database tables on startup safely
try:
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables initialized successfully.")
except Exception as e:
    print(f"⚠️ Warning: Database tables could not be initialized at startup: {e}")

app = FastAPI(title="MediCore Hospital Management API")

# Enable CORS so the frontend can interact with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under both direct paths and /api prefix for compatibility
for prefix in ["", "/api"]:
    app.include_router(appointments.router, prefix=f"{prefix}/appointments", tags=["Appointments"])
    app.include_router(patients.router, prefix=f"{prefix}/patients", tags=["Patients"])
    app.include_router(doctors.router, prefix=f"{prefix}/doctors", tags=["Doctors"])
    app.include_router(auth.router, prefix=f"{prefix}/auth", tags=["Authentication"])

@app.get("/health")
@app.get("/api/health")
async def health_check():
    """Health check endpoint used by AWS Elastic Beanstalk and ALB."""
    return {"status": "healthy", "service": "MediCore HMS API"}

@app.get("/stats")
@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Dashboard stats used by the frontend."""
    try:
        doctors_count = db.query(models.Doctor).count()
        appointments_count = db.query(models.Appointment).count()
        return {"doctors": doctors_count, "appointments": appointments_count}
    except Exception as e:
        return {"doctors": 0, "appointments": 0, "warning": "Database not reachable", "detail": str(e)}

# Serve frontend static build in production/Docker
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend_dist")
if not os.path.exists(FRONTEND_DIST):
    LOCAL_DIST = os.path.join(BASE_DIR, "frontend", "dist")
    if os.path.exists(LOCAL_DIST):
        FRONTEND_DIST = LOCAL_DIST

if os.path.exists(FRONTEND_DIST):
    assets_dir = os.path.join(FRONTEND_DIST, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/")
    async def serve_index():
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))

    @app.exception_handler(404)
    async def not_found_handler(request: Request, exc):
        path = request.url.path
        if not path.startswith(("/api", "/appointments", "/patients", "/doctors", "/auth", "/stats", "/health")):
            index_path = os.path.join(FRONTEND_DIST, "index.html")
            if os.path.exists(index_path):
                return FileResponse(index_path)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html")) if os.path.exists(os.path.join(FRONTEND_DIST, "index.html")) else {"detail": "Not Found"}
else:
    @app.get("/")
    async def root():
        """Fallback root endpoint when frontend build is not packaged."""
        return {"status": "online", "message": "MediCore HMS API is running"}
