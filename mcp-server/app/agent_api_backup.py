
import os
from pathlib import Path
from contextlib import asynccontextmanager

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
import traceback


# Load local backend secrets during development.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ENV = PROJECT_ROOT / "backend" / ".env"

if BACKEND_ENV.exists():
    load_dotenv(BACKEND_ENV, override=False)

# Also load MCP service environment variables.
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)

MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8001/mcp",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY is not configured.")
    yield


app = FastAPI(
    title="Twiggy Genie Agent API",
    description="Gemini-powered AI agent using Twiggy Genie MCP tools",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
        )

    scheme, separator, token = authorization.partition(" ")

    if (
        not separator
        or scheme.lower() != "bearer"
        or not token.strip()
    ):
        raise HTTPException(
            status_code=401,
            detail="Use Authorization: Bearer <token>.",
        )

    return token.strip()


async def discover_mcp_tools(token: str):
    headers = {
        "Authorization": f"Bearer {token}",
    }

    async with httpx.AsyncClient(
        headers=headers,
        timeout=30.0,
    ) as http_client:

        async with streamable_http_client(
            MCP_SERVER_URL,
            http_client=http_client,
        ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream,
            ) as session:

                await session.initialize()
                result = await session.list_tools()

                return [
    {
        "name": tool.name,
        "description": tool.description or "",
        "inputSchema": tool.input_schema,
    }
    for tool in result.tools
]


@app.get("/")
async def root():
    return {
        "message": "Twiggy Genie Agent API",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "twiggy-genie-agent",
    }


@app.get("/tools")
async def get_available_tools(
    authorization: str | None = Header(default=None),
):
    token = extract_bearer_token(authorization)

    try:
        tools = await discover_mcp_tools(token)

        return {
            "count": len(tools),
            "tools": tools,
        }

    except HTTPException:
        raise

    except Exception as error:
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail=f"Unable to connect to MCP server: {str(error)}",
    )
