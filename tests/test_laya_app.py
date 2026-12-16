"""Installable client and per-role generation configuration."""

import json
from unittest.mock import patch

from production.config import Settings
from production.inference import LocalModels


def test_role_selection_and_default():
    with patch.dict("os.environ", {
        "SD1_MODEL_ID": "base", "SD1_FAMILY_MODEL_ID": "family:v1",
        "SD1_CRIMINAL_MODEL_ID": "criminal:v2", "SD1_GENERAL_MODEL_ID": "  ",
    }, clear=True):
        settings = Settings.from_env()
    engine = object.__new__(LocalModels)
    engine.profile_models = settings.profile_models
    engine.model_id = settings.model_id
    for role, expected in (("family", "family:v1"), ("criminal", "criminal:v2"), ("general", "base")):
        assert json.loads(engine.chat_payload(role, []))["model"] == expected
