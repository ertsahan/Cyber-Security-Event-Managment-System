from __future__ import annotations
from enum import Enum
from typing import final

@final
class IncidentType(str, Enum):
    PHISHING = "PhishingIncident"
    MALWARE = "MalwareIncident"
    UNAUTHORIZED_ACCESS = "UnauthorizedAccessIncident"
