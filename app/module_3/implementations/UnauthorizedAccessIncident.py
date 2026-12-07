from base.IncidentBase import IncidentBase
<<<<<<< HEAD
=======
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus
>>>>>>> f5aabc964e46a81d08d04bfb06015f37a501a358
import ipaddress

"""yetkisiz erişim olmasın diye kullanacağımız class"""
class UnauthorizedAccessIncident (IncidentBase):
    def __init__(self, incident_id,asset_id, description,username,ip_address,attempt_count,is_authorized,access_time):
        super().__init__(incident_id,asset_id,description)
        self.username=username
        self.ip_address=ip_address
        self.attempt_count=attempt_count
        self.is_authorized = is_authorized
<<<<<<< HEAD
        self.accesss_time =access_time
=======
        self.access_time =access_time
>>>>>>> f5aabc964e46a81d08d04bfb06015f37a501a358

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
<<<<<<< HEAD
        self._ip_address=value
=======
        self._ip_address=value

    """ilk abstractmethodumuzu sınıfımıza tanımlayalım"""
    def calculate_priority(self):
        if self.is_authorized:
            self.priority = ThreatLevelStatus.LOW.labels
        elif self.attempt_count <= 2:
            self.priority = ThreatLevelStatus.MEDIUM.labels
        elif self.attempt_count <= 5:
            self.priority = ThreatLevelStatus.HIGH.labels
        else:
            self.priority = ThreatLevelStatus.CRITICAL.labels
        return self.priority
    
    """ikinci abstractmethodumuzu sınıfımıza tanımlayalım"""
    def get_details(self):
        return {
        "incident_id": self.incident_id,
        "asset_id": self.asset_id,
        "description": self.description,
        "username": self.username,
        "ip_address": self.ip_address,
        "attempt_count": self.attempt_count,
        "is_authorized": self.is_authorized,
        "access_time": self.access_time
        }

    def to_dict(self):
        veri = super().to_dict()
        veri["username"] = self.username
        veri["ip_address"]=self.ip_address
        veri["attempt_count"]=self.attempt_count
        veri["is_authorized"]=self.is_authorized
        veri["access_time"]=self.access_time.isoformat()
        return veri
>>>>>>> f5aabc964e46a81d08d04bfb06015f37a501a358
