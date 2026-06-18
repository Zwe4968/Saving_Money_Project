import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import init_db
from routes import auth, accounts, liabilities, transactions, dashboard, reports

os.makedirs(os.path.join("uploads", "avatars"), exist_ok=True)

app = FastAPI(
    title="FinVue API",
    description="Python Backend REST API for FinVue Personal Finance Application",
    version="1.0.0"
)

# Enable CORS (Cross-Origin Resource Sharing)
# Allows the Vue 3 frontend (usually running on http://localhost:5173 or similar) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, specify the exact domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files (e.g. profile photos) statically
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Register API Routers
app.include_router(auth.router, prefix="/api")
app.include_router(accounts.router, prefix="/api")
app.include_router(liabilities.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(reports.router, prefix="/api")

@app.on_event("startup")
def startup_event():
    """Initializes the database connection and creates tables if they do not exist."""
    print("Initializing database...")
    init_db()
    print("Database initialized.")

@app.get("/")
def read_root():
    return {"message": "Welcome to the FinVue API. Use /docs or /redoc for documentation."}
