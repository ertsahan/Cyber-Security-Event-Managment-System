from implementations.PhishingIncident import PhishingIncident
from implementations.MalwareIncident import MalwareIncident
from implementations.UnauthorizedAccessIncident import UnauthorizedAccessIncident
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from exceptions.IncidentNotFoundError import IncidentNotFoundError
from implementations.enums.IncidentType import IncidentType
from  base.IncidentBase import IncidentBase
from datetime import datetime
import json

"""verileri saklamamıza yarayan sınıf"""
class IncidentRepository():
    def __init__(self):
        self.incidents = []

    """Gerçekleşen olayları saklama fonksiyonu"""
    def add_incident(self,incident):
        for mevcut in self.incidents:
            if mevcut.incident_id == incident.incident_id:
                raise ValueError("Bu olay ID'si zaten kayıtlı.")

        if not isinstance (incident,IncidentBase):
            raise ValueError("Geçersiz olay türü")

        self.incidents.append(incident)

    """kayıtlı olayları döndürür"""
    def get_all_incidents(self):
        return self.incidents
    
    """ıd ile olayı bulan fonksiyon"""
    def get_incident_by_id(self,incident_id):
        """ıd bulması için forla dönmek lazım incidents de """
        for incident in self.incidents :
            if incident.incident_id == incident_id :
                return incident
        raise IncidentNotFoundError("Aranan olay sistemde bulunamadı!")
        
    """olay silme fonksiyonu"""
    def delete_incident(self,incident_id):
        olay = self.get_incident_by_id(incident_id)
        self.incidents.remove(olay)
        return True
         
         
    """verileri jsona yazıyoruz"""  
    def save_to_json(self,dosya_adi):
        veriler = []       
        for olay in self.incidents:
                    veriler.append(olay.to_dict())
        with open(dosya_adi, "w", encoding="utf-8") as dosya:
            json.dump(veriler,dosya,ensure_ascii=False, indent=4)
    
    def load_from_json(self, dosya_adi: str) -> None:
        with open(dosya_adi, "r", encoding="utf-8") as dosya:
            veriler = json.load(dosya)
            self.incidents.clear()
            for veri in veriler:
                try:
                    olay_turu = IncidentType(veri["incident_type"])
                except ValueError as exc:
                    raise ValueError(f"Bilinmeyen olay türü: {veri.get('incident_type')}") from exc

                if olay_turu == IncidentType.PHISHING:
                    olay = PhishingIncident(
                        incident_id=veri["incident_id"],
                        asset_id=veri["asset_id"],
                        description=veri["description"],
                        sender_email=veri["sender_email"],
                        email_subject=veri["email_subject"],
                        suspicious_link=veri["suspicious_link"],
                        has_suspicious_link=veri["has_suspicious_link"],
                    )
                elif olay_turu == IncidentType.MALWARE:
                    olay = MalwareIncident(
                        incident_id=veri["incident_id"],
                        asset_id=veri["asset_id"],
                        description=veri["description"],
                        file_hash=veri["file_hash"],
                        malware_name=veri["malware_name"],
                        threat_level=ThreatLevelStatus(veri["threat_level"]),
                    )
                elif olay_turu == IncidentType.UNAUTHORIZED_ACCESS:
                    olay = UnauthorizedAccessIncident(
                        incident_id=veri["incident_id"],
                        asset_id=veri["asset_id"],
                        description=veri["description"],
                        username=veri["username"],
                        ip_address=veri["ip_address"],
                        attempt_count=veri["attempt_count"],
                        is_authorized=veri["is_authorized"],
                        access_time=datetime.fromisoformat(veri["access_time"]),
                    )
                # Olayın eski bilgilerini geri yüklüyoruz
                olay.status = veri["status"]
                olay._priority = veri["priority"]
                olay._opened_at = datetime.fromisoformat(veri["opened_at"])

                if veri["closed_at"] is not None:
                    olay._closed_at = datetime.fromisoformat(veri["closed_at"])
                self.incidents.append(olay)
            
            