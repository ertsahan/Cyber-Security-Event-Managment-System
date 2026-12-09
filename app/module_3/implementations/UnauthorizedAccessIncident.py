from base.IncidentBase import IncidentBase
import ipaddress

"""yetkisiz erişim olmasın diye kullanacağımız class"""
class UnauthorizedAccessIncident (IncidentBase):
    def __init__(self, incident_id,asset_id, description,username,ip_address,attempt_count,is_authorized,access_time):
        super().__init__(incident_id,asset_id,description)
        self.username=username
        self.ip_address=ip_address
        self.attempt_count=attempt_count
        self.is_authorized = is_authorized
        self.accesss_time =access_time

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
