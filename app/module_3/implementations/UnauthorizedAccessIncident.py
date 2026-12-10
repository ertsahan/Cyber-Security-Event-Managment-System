from base.IncidentBase import IncidentBase
from implementations.enums.IncidentType import IncidentType
import ipaddress

"""yetkisiz erişim olmasın diye kullanacağımız class"""
class UnauthorizedAccessIncident (IncidentBase):
    def __init__(self, incident_id,asset_id, description,username,ip_address,attempt_count,is_authorized,access_time):
        super().__init__(incident_id,asset_id,description)
        self.username=username
        self.ip_address=ip_address
        self.attempt_count=attempt_count
        self.is_authorized = is_authorized
        self.access_time =access_time

    @property
    def username (self):
        return self._username
    @username.setter
    def username (self,value):
        if not isinstance (value ,str) or value.strip() =="":
            raise ValueError ("username boş olmamalı")
        self._username = value

    @property
    def ip_address (self):
        return self._ip_address
    @ip_address.setter
    def ip_address(self,value):
        if not isinstance (value ,str) or value.strip() =="":
            raise ValueError ("ip_address boş olmamalı")
        try:
            ipaddress.IPv4Address(value)
        except ValueError:
            raise ValueError("Geçersiz IPv4 adresi!")
        self._ip_address=value

    """Öncelik belirler"""
    def calculate_priority(self):
        if self.attempt_count >= 10:
            self.priority= "Kritik"
        elif self.attempt_count >= 5:
            self.priority= "Yüksek"
        elif self.attempt_count >= 2:
            self.priority= "Orta"
        else:
            self.priority= "Düşük"
        
        return self.priority

    def get_details(self):
        return {
        "incident_id": self.incident_id,
        "username": self.username,
        "ip_address": self.ip_address,
        "attempt_count": self.attempt_count,
        "is_authorized": self.is_authorized,
        "access_time": self.access_time
        }

    def to_dict(self):
        return {
        "incident_id": self.incident_id,
        "asset_id": self.asset_id,
        "description": self.description,
        "status": self.status,
        "priority": self.priority,
        "opened_at": self.opened_at.isoformat(),
        "closed_at": self.closed_at.isoformat() if self.closed_at else None,
        "incident_type": IncidentType.UNAUTHORIZED_ACCESS.value,
        "username": self.username,
        "ip_address": self.ip_address,
        "attempt_count": self.attempt_count,
        "is_authorized": self.is_authorized,
        "access_time": self.access_time.isoformat()
        }