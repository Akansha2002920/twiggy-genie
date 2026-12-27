
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from seed_data import main as seed_database
from app.api.restaurants import router as restaurants_router

# Import all models so SQLAlchemy registers their tables.
from app.models import (
    Restaurant,
    Dish,
    User,
    Cart,
    CartItem,
    Order,
    OrderItem,
)
import threading

from app.services.order_simulator import run_order_simulator

# Create database tables.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering and restaurant commerce API",
    version="1.0.0",
)
app.include_router(restaurants_router)
from app.api.auth import router as auth_router
app.include_router(auth_router)

from app.api.eval import router as eval_router
app.include_router(eval_router)

from app.api.cart import router as cart_router
app.include_router(cart_router)

from app.api.orders import router as orders_router
app.include_router(orders_router)

# Frontend development access.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://twiggy-genie-frontend-u815.onrender.com",
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "twiggy-genie-backend",
    }

@app.on_event("startup")
def start_order_simulator():
    seed_database()
    simulator_thread = threading.Thread(
        target=run_order_simulator,
        daemon=True,
    )

    simulator_thread.start()

    print("Twiggy Genie order simulator started.")

