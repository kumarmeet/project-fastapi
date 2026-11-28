from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from auth.routes import auth_router
from books.routes import book_router
from config import Config
from db.main import init_db
from db.redis import token_blocklist
from reviews.routes import review_router

from errors import register_error_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print(f"{"*" * 10} Application starting.... {"*" * 10}")
    ## using alembic migration so we don't need this, otherwise it will alter db using models of sqlmodel
    # await init_db()

    await token_blocklist.ping()
    print("Redis connected successfully")

    yield

    await token_blocklist.aclose()
    print("Redis connection closed")

    # Shutdown
    print(f"{"*" * 10} Application shutting down... {"*" * 10} ")


app = FastAPI(
    title=Config.PROJECT_NAME,
    description=Config.DESCRIPTION,
    version=Config.VERSION,
    lifespan=lifespan,
)

register_error_handlers(app)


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
app.include_router(review_router, prefix=f"/api/{Config.VERSION}/reviews", tags=["reviews"])
