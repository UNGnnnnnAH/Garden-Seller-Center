from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.database import mongo_manager
from app.routers.auth import router as auth_router
from app.routers.coupon import router as coupon_router
from app.routers.dashboard import router as dashboard_router
from app.routers.merchant import router as merchant_router
from app.routers.order import router as order_router
from app.routers.product import router as product_router
from app.routers.rbac import router as rbac_router
from app.routers.user import router as user_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    await mongo_manager.connect()
    try:
        yield
    finally:
        await mongo_manager.close()


settings = get_settings()
app = FastAPI(title=settings.app_name, lifespan=lifespan)
Path("static/uploads/products").mkdir(parents=True, exist_ok=True)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(rbac_router, prefix=settings.api_prefix)
app.include_router(coupon_router, prefix=settings.api_prefix)
app.include_router(dashboard_router, prefix=settings.api_prefix)
app.include_router(merchant_router, prefix=settings.api_prefix)
app.include_router(order_router, prefix=settings.api_prefix)
app.include_router(product_router, prefix=settings.api_prefix)
app.include_router(user_router, prefix=settings.api_prefix)
app.mount("/static", StaticFiles(directory="static"), name="static")
