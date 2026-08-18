import sys
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db.session import engine, Base

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from app.api.health import router as health_router
from app.api.scans import router as scans_router
from app.api.demo import router as demo_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables on startup if they do not exist
    Base.metadata.create_all(bind=engine)
    
    # Auto-seed standard SIH reference brands if empty
    from app.db.session import SessionLocal
    from app.db.models import Brand
    db = SessionLocal()
    try:
        if db.query(Brand).count() == 0:
            print("[SERVER LOG] Seeding SIH reference brands...")
            default_brands = [
                Brand(name="Google", domain="google.com"),
                Brand(name="Microsoft", domain="microsoft.com"),
                Brand(name="Amazon", domain="amazon.com"),
                Brand(name="PayPal", domain="paypal.com")
            ]
            db.bulk_save_objects(default_brands)
            db.commit()
            print("[SERVER LOG] Seeding complete.")
    except Exception as e:
        print(f"[SERVER LOG] Seeding error: {str(e)}")
    finally:
        db.close()
    yield

    # Shutdown logic (if any) goes here

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health_router, prefix=settings.API_V1_STR, tags=["System"])
app.include_router(scans_router, prefix=settings.API_V1_STR, tags=["Scans"])
app.include_router(demo_router)
