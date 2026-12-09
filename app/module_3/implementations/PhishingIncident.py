from base.IncidentBase import IncidentBase
from .enums.ThreatLevelStatus import ThreatLevelStatus
from typing import final

"""burada oltalama saldırıları için class oluşturdum link , e-mail kontrollerini gerçekleştireceğiz"""
@final
class PhishingIncident (IncidentBase):
    def __init__(self,incident_id, asset_id, description,sender_email,email_subject,suspicious_link,has_suspicious_link:bool):
        super().__init__(incident_id, asset_id, description )
        self.sender_email= sender_email
        self.email_subject =email_subject
        self.suspicious_link=suspicious_link
        self.has_suspicious_link = has_suspicious_link

    """öncelik hesaplayan methodumuz"""
    def calculate_priority(self):
        if self.has_suspicious_link:
            self.priority = ThreatLevelStatus.HIGH.labels
        else:
            self.priority = ThreatLevelStatus.LOW.labels
        return self.priority

    """olayın ayrıntılarını getiren method"""
    def get_details(self):
            return {"incident_id":self.incident_id ,
                    "asset_id":self.asset_id , 
                    "description": self.description ,
                    "sender_email": self.sender_email ,
                    "email_subject":self.email_subject , 
                    "suspicious_link":self.suspicious_link,
                    "has_suspicious_link":self.has_suspicious_link}
    """şüpheli bağlantı kotrolleri """
    @property
    def has_suspicious_link(self):
        return self._has_suspicious_link
    @has_suspicious_link.setter
    def has_suspicious_link (self,value):
        if not isinstance(value, bool):
            raise ValueError("value boolean olmalıdır!")
        self._has_suspicious_link = value

    """burada gönderen e-maillerin doğruluğunu kontrol ediyoruz"""
    @property
    def sender_email(self):
        return self._sender_email
    @sender_email.setter 
    def sender_email (self,value):
        if not isinstance(value,str) or value.strip()=="" :
            raise ValueError ("value str olmalı ve boş olmamalı")
        if "@"not in value :
            raise ValueError(" E-mail de @ işaretli olmalı") 
        self._sender_email = value

    """burada gönderilen e-mail içeriğini kontrolünü yapıyoruz """
    @property
    def email_subject (self):
        return self._email_subject
    @email_subject.setter
    def email_subject(self,value):
        if not isinstance(value,str) or value.strip()=="" :
            raise ValueError ("value str olmalı ve boş olmamalı")
        self._email_subject = value

    """gönderilen linklerin kontrolleri"""
    @property
    def suspicious_link(self):
        return self._suspicious_link
    @suspicious_link.setter
    def suspicious_link(self,value):
        if not isinstance (value,str) or value.strip()=="":
            raise ValueError ("link str ve boş olmamalı")
        if "http" not in value and "https" not in value:
            raise ValueError ("Geçersiz link")
        self._suspicious_link = value

    def to_dict(self):
        veri = super().to_dict()
        veri["sender_email"] = self.sender_email
        veri["email_subject"] = self.email_subject
        veri["suspicious_link"] =  self.suspicious_link
        veri ["has_suspicious_link"] = self.has_suspicious_link
        return veri