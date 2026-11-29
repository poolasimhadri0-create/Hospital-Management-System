# Hospital-Management-System (MediCore HMS)

A modern full-stack Hospital Management System built with **FastAPI** (Python) and **React + Vite**.

---

## 🚀 Features & Architecture
- **Backend**: FastAPI with SQLAlchemy ORM and PyMySQL, supporting MySQL 8 (AWS RDS compatible).
- **Frontend**: React 18, Vite, Three.js 3D animations.
- **Unified Production Container**: Multi-stage Docker build packaging both Frontend and Backend into a single high-performance Docker container.
- **AWS Ready**: Ready for AWS Elastic Beanstalk (Docker platform) and AWS CodePipeline / CodeBuild CI/CD.

---

## 🐳 Docker Deployment (AWS Elastic Beanstalk / Local)

### 1. Build and Run with Docker
```bash
# Build the Docker image
docker build -t hospital-management-system:latest .

# Run the container
docker run -p 8000:8000 \
  -e DB_HOST=your-rds-endpoint.amazonaws.com \
  -e DB_USER=root \
  -e DB_PASSWORD=your_password \
  -e DB_NAME=hospital_db \
  hospital-management-system:latest
```

Application will be accessible at `http://localhost:8000` (Frontend UI) and `http://localhost:8000/health` (Health Check).

### 2. Local Full-Stack with Docker Compose
To run both the application and a local MySQL database:
```bash
docker compose up --build
```

---

## ☁️ AWS Elastic Beanstalk & CodePipeline Setup

### AWS Elastic Beanstalk Configuration:
1. **Platform**: Select **Docker** (running on 64bit Amazon Linux 2023 or Amazon Linux 2).
2. **Environment Variables**: In Beanstalk Configuration -> Software -> Environment properties, configure:
   - `DB_HOST`: Your AWS RDS MySQL endpoint
   - `DB_USER`: RDS Master Username
   - `DB_PASSWORD`: RDS Master Password
   - `DB_NAME`: Database name (e.g., `hospital_db`)
   - `DB_PORT`: `3306`
   - `PORT`: `8000`
3. **Health Check**:
   - The health check path is set to `/health` (via `.ebextensions/01_env.config`).

### AWS CodePipeline / CodeBuild:
- `buildspec.yml` is included in the root directory for automated build and artifact packaging.
- AWS CodePipeline will automatically build the application and deploy the artifact to Elastic Beanstalk.

---

## 💻 Local Development Setup (Without Docker)

### Backend (FastAPI)
1. Create and activate a virtual environment:
   ```bash
   python -m venv backend/venv
   backend\Scripts\activate   # On Windows
   # source backend/bin/activate  # On Linux/Mac
   ```
2. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. Run the backend server:
   ```bash
   uvicorn backend.main:app --reload
   ```
   Backend available at `http://127.0.0.1:8000`.

### Frontend (React + Vite)
1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
2. Run development server:
   ```bash
   npm run dev
   ```
   Frontend available at `http://127.0.0.1:5173`.
