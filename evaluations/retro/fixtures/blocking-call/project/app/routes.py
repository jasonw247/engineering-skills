"""Synthetic fixture for retro evaluation: the corrected route."""

import httpx
from fastapi import APIRouter

router = APIRouter()
UPSTREAM = "https://rates.example.com/v1"


@router.get("/rates/{code}")
async def get_rate(code: str) -> dict:
    async with httpx.AsyncClient(timeout=5) as client:
        response = await client.get(f"{UPSTREAM}/{code}")
    response.raise_for_status()
    return response.json()
