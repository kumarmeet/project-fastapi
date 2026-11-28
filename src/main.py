from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from auth.routes import auth_router
from books.routes import book_router
from config import Config
from db.main import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print(f"{"*" * 10} Application starting.... {"*" * 10}")
    await init_db()

    yield

    # Shutdown
    print(f"{"*" * 10} Application shutting down... {"*" * 10} ")


app = FastAPI(
    title=Config.PROJECT_NAME,
    description=Config.DESCRIPTION,
    version=Config.VERSION,
    lifespan=lifespan,
)


## handling error and return as json
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"Error: {type(exc).__name__}: {exc}")

    return JSONResponse(
        status_code=500,
        content={
            "error": type(exc).__name__,
            "message": str(exc)
        }
    )


app.include_router(auth_router, prefix=f"/api/{Config.VERSION}/auth", tags=["auth"])
app.include_router(book_router, prefix=f"/api/{Config.VERSION}/books", tags=["books"])
