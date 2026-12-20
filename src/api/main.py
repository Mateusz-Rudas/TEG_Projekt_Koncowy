from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Asystent reklamacji i zwrotow")


class Health(BaseModel):
    status: Literal["ok"] = "ok"


@app.get("/health")
def health() -> Health:
    """Pozwala sprawdzic, ze backend dziala."""
    return Health()
