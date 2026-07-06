from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uuid
import time


app = FastAPI()

EMAIL = "24f1002802@ds.study.iitm.ac.in"

ALLOWED_ORIGIN = "https://app-wdjan7.example.com"

RATE_LIMIT = 12
WINDOW = 10

rate_store = {}


# -------- CORS --------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        ALLOWED_ORIGIN,
        # allow grader page
        "https://exam.sanand.workers.dev",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------- Request Context + Rate Limit --------
@app.middleware("http")
async def middleware(request: Request, call_next):

    request_id = request.headers.get(
        "X-Request-ID",
        str(uuid.uuid4())
    )

    client_id = request.headers.get(
        "X-Client-Id"
    )


    # only rate limit clients with header
    if client_id:

        now = time.time()

        if client_id not in rate_store:
            rate_store[client_id] = []


        rate_store[client_id] = [
            t for t in rate_store[client_id]
            if now - t < WINDOW
        ]


        if len(rate_store[client_id]) >= RATE_LIMIT:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "rate limit exceeded"
                },
                headers={
                    "Retry-After": "10",
                    "X-Request-ID": request_id
                }
            )


        rate_store[client_id].append(now)


    request.state.request_id = request_id

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    return response



# -------- Endpoint --------
@app.get("/ping")
def ping(request: Request):

    return {
        "email": EMAIL,
        "request_id": request.state.request_id
    }