from base.IncidentBase import IncidentBase
from datetime import datetime
from exceptions.InvalidIncidentError import InvalidIncidentError
from exceptions.IncidentAlreadyClosedError import IncidentAlreadyClosedError
from exceptions.IncidentNotFoundError import IncidentNotFoundError
"""Servi sınıfımız"""
class IncidentService:

    def __init__(self,repository):
        self.repository = repository
        self.incidents = repository.incidents

    """olay ekleme fonksiyonu"""
    def add_incident(self,incident):
        if not isinstance(incident, IncidentBase):
            raise InvalidIncidentError("Geçersiz tür")
        
        for mevcut in self.incidents:
            if incident.incident_id == mevcut.incident_id:
                raise InvalidIncidentError("Bu olay ID'si zaten kullanılıyor.")
        self.incidents.append(incident)

    """öncelik hesaplama fonksiyonu"""
    def calculate_priority(self, incident):
        if not isinstance(incident, IncidentBase):
            raise InvalidIncidentError("Geçersiz olay türü!")
        return incident.calculate_priority()
    
    """closed olmuş bir olayın durumunun değişmemesi için fonksiyon"""
    def update_status(self, incident, new_status):
        if incident not in self.incidents:
            raise IncidentNotFoundError ("Sistemde olaya rastlanmadı")
        gecerli_durumlar = ["new", "investigating", "contained", "closed"]
        if new_status not in gecerli_durumlar:
            raise InvalidIncidentError("Geçersiz olay durumu!")
        if incident.status =="closed":
            raise IncidentAlreadyClosedError("olay kapatılmış")
        incident.status=new_status
        if new_status == "closed":
            incident._closed_at = datetime.now()
        return incident.status

    """Tüm olayları kontrol edip açık olanları listelemeye yarayan method"""
    def get_open_incidents(self):
        open_incidents = []
        for incident in self.incidents:
            if incident.status != "closed":
                open_incidents.append(incident)
        return open_incidents

    """gerçekleşen olayların sayısını belirleyen fonksiyon"""
    def get_incident_statistics(self):
        "olayları sözlük içinde tutalım"
        statistics = {}
        for incident in self.incidents:
            incident_type = type(incident).__name__
            """olay yoksa olayı ekleyelim varsa sayısını 1 arttıralm"""
            if incident_type not in statistics :
                statistics[incident_type] = 1
            elif incident_type in statistics:
                statistics[incident_type] += 1
        return statistics
    
    """olayların ne kadar sürede kapatıldığını göreilmek için fonksiyon"""
    def calculate_average_closure_time(self):
        toplam_saniye = 0
        kapanan_olay_sayısı = 0
        for incident in self.incidents:
            if incident.status == "closed" and incident.closed_at is not None and incident.opened_at is not None:
                gerçekleştiği_süre = incident.closed_at - incident.opened_at
                toplam_saniye += gerçekleştiği_süre.total_seconds()
                kapanan_olay_sayısı += 1
        if kapanan_olay_sayısı == 0:
            return 0
        ortalama = toplam_saniye / kapanan_olay_sayısı
        return ortalama
    