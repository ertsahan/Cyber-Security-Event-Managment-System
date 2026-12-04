from base import IncidentBase
from .enums.ThreatLevelStatus import ThreatLevelStatus
from typing import final

@final
class PhishingIncident (IncidentBase):
    def __init__(self,incident_id, asset_id, description,sender_email,email_subject,suspicious_link,has_suspicious_link:bool):
        super().__init__(incident_id, asset_id, description )
        self.sender_email= sender_email
        self.email_subject =email_subject
        self.suspicious_link=suspicious_link
        self.has_suspicious_link = has_suspicious_link


    def calculate_priority(self) :
        if self.has_suspicious_link:
            return ThreatLevelStatus.HIGH
        return ThreatLevelStatus.LOW