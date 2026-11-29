import os
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.orm import Session
from backend.database import engine, Base, get_db, SessionLocal
from backend.routes import appointments, patients, doctors, auth
from backend import models

# Initialize database tables and seed initial demo data if empty
try:
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables initialized successfully.")
    
    db_seed = SessionLocal()
    try:
        # Seed default admin if no users exist
        if db_seed.query(models.User).count() == 0:
            admin_user = models.User(username="admin", password="password123", role="admin")
            db_seed.add(admin_user)
            db_seed.commit()
            print("👤 Seeded initial admin account: username='admin', password='password123'")

        # Seed initial doctors so portal works out-of-the-box
        if db_seed.query(models.Doctor).count() == 0:
            db_seed.add_all([
                models.Doctor(name="Dr. Sarah Johnson", specialization="Cardiology"),
                models.Doctor(name="Dr. Ramesh Kumar", specialization="Neurology"),
                models.Doctor(name="Dr. Emily Chen", specialization="Pediatrics"),
            ])
            db_seed.commit()
            print("🩺 Seeded initial doctor profiles")
    except Exception as seed_err:
        print(f"Note on initial seed: {seed_err}")
    finally:
        db_seed.close()
except Exception as e:
    print(f"⚠️ Warning: Database initialization: {e}")

app = FastAPI(title="MediCore Hospital Management API")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under both direct paths and /api prefix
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
        return {"doctors": 0, "appointments": 0, "warning": "Database error", "detail": str(e)}

# Serve frontend static build in production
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

    @app.exception_handler(StarletteHTTPException)
    async def custom_404_handler(request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404:
            path = request.url.path
            if not path.startswith(("/api", "/appointments", "/patients", "/doctors", "/auth", "/stats", "/health")):
                index_path = os.path.join(FRONTEND_DIST, "index.html")
                if os.path.exists(index_path):
                    return FileResponse(index_path)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
else:
    @app.get("/")
    async def root():
        """Fallback root endpoint when frontend build is not packaged."""
        return {"status": "online", "message": "MediCore HMS API is running"}
