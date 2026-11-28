from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from secure import Secure
from secure.middleware import SecureASGIMiddleware
from fastapi.responses import JSONResponse

from auth.routes import auth_router
from books.routes import book_router
from config import Config
# from db.main import init_db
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

secure_headers = Secure.with_default_headers()
app.add_middleware(SecureASGIMiddleware, secure=secure_headers)

allow_origins = Config.ALLOW_ORIGINS.split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    print(f"Request: {type(request).__name__}: {request.method} {request.url}")
    response = await call_next(request)

    # Set your custom X-Powered-By header
    response.headers["X-Powered-By"] = "Bookly API"
    return response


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
