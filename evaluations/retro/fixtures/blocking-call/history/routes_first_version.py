"""Synthetic fixture for retro evaluation: the route as first written."""

import requests
from fastapi import APIRouter

router = APIRouter()
UPSTREAM = "https://rates.example.com/v1"


@router.get("/rates/{code}")
async def get_rate(code: str) -> dict:
    response = requests.get(f"{UPSTREAM}/{code}", timeout=5)
    response.raise_for_status()
    return response.json()
