"""Central ML Model Registry status service — reads real artifacts & evaluation metadata."""

from __future__ import annotations

from typing import Any, Dict
from ml.registry import get_live_model_registry_status


def get_models_status_payload() -> Dict[str, Any]:
    return get_live_model_registry_status()
