"""Wywołania istniejącego API sklepu."""

import os

import httpx

API_URL = os.environ.get("KMS_API_URL", "http://127.0.0.1:8000")


def _request(method: str, path: str, body: dict | None = None):
    response = httpx.request(method, f"{API_URL}{path}", json=body, timeout=10)
    response.raise_for_status()
    return response.json()


def get_orders() -> list[dict]:
    return _request("GET", "/orders")


def get_tickets() -> list[dict]:
    return _request("GET", "/tickets")


def assess_case(case: dict) -> dict:
    return _request("POST", "/cases/assess", case)


def create_ticket(case: dict) -> dict:
    return _request("POST", "/tickets", case)
