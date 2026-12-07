from implementations.PhishingIncident import PhishingIncident
from implementations.MalwareIncident import MalwareIncident
from implementations.UnauthorizedAccessIncident import UnauthorizedAccessIncident
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from exceptions.IncidentNotFoundError import IncidentNotFoundError

from datetime import datetime
import json

"""verileri saklamamıza yarayan sınıf"""
class IncidentRepository():
    def __init__(self):
        self.incidents = []

    """Gerçekleşen olayları saklama fonksiyonu"""
    def add_incident(self,incident):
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
    
    def load_from_json(self,dosya_adi):
        with open(dosya_adi,"r",encoding="utf-8") as dosya :
            veriler = json.load(dosya) 
            self.incidents.clear()  
            for veri in veriler:
                olay_türü= veri["incident_type"]

                if olay_türü == "PhishingIncident":
                    olay = PhishingIncident(
                            incident_id=veri["incident_id"],
                            asset_id=veri["asset_id"],
                            description=veri["description"],
                            sender_email=veri["sender_email"],
                            email_subject=veri["email_subject"],
                            suspicious_link=veri["suspicious_link"],
                            has_suspicious_link=veri["has_suspicious_link"])
                    self.incidents.append(olay)

                elif olay_türü == "MalwareIncident":
                    olay = MalwareIncident(
                        incident_id = veri["incident_id"],
                        asset_id = veri["asset_id"],
                        description = veri ["description"],
                        file_hash = veri["file_hash"],
                        malware_name = veri ["malware_name"],
                        threat_level=ThreatLevelStatus(veri["threat_level"]))
                    self.incidents.append(olay)

                elif olay_türü == "UnauthorizedAccessIncident":
                     olay= UnauthorizedAccessIncident(
                        incident_id = veri ["incident_id"],
                        asset_id=veri ["asset_id"],
                        description=veri ["description"],
                        username = veri ["username"],
                        ip_address = veri ["ip_address"],
                        attempt_count = veri ["attempt_count"],
                        is_authorized = veri ["is_authorized"],
                        access_time=datetime.fromisoformat(veri["access_time"]))
                     self.incidents.append(olay)
                else:
                    raise ValueError("Bilinmeyen olay türü!")
            
            