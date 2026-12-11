from base.IncidentBase import IncidentBase
from datetime import datetime
from exceptions.InvalidIncidentError import InvalidIncidentError
from exceptions.IncidentAlreadyClosedError import IncidentAlreadyClosedError
from exceptions.IncidentNotFoundError import IncidentNotFoundError
"""Servis sınıfımız"""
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
        self.repository.add_incident(incident)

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
    """Olay filitreleme fonksiyonu"""
    def get_incidents_by_status(self, status):
        gecerli_durumlar = ["new", "investigating", "contained", "closed"]
        if status not in gecerli_durumlar:
            raise InvalidIncidentError("Geçersiz olay durumu!")
        bulunan_olaylar = []

        for incident in self.incidents:
            if incident.status == status:
                bulunan_olaylar.append(incident)
        return bulunan_olaylar
    """Önceliğini belirttiğimiz olayları listeler"""
    def get_incident_by_priority (self,priority):
        bulunan_olay= []
        for incident in self.incidents :
            if incident.priority== priority:
                bulunan_olay.append(incident)

        return bulunan_olay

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

    """Olayları öncelik seviyesine göre sıralayan fonksiyon"""
    def get_incidents_by_priority_order(self):
        öncelik_sırası={
            "Kritik":4,#önemli olana büyük rakam veriyoruz sonda görünsün diye
            "Yüksek":3,
            "Orta":2,
            "Düsüş":1}
        sıralanmış_olaylar =sorted(
            #lambda tek satırlık fonksiyon oluşturmamıza yarıyor lambda ile öncelik değerini sıraladım 
            self.incidents,key=lambda incident: öncelik_sırası.get(incident.priority,0),
            reverse=True)#reversle sonda olan olayı en öne alıyoruz
        return sıralanmış_olaylar
    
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

    """Verdiğimiz tarih aralığında olan olayları getirir"""
    def get_incident_by_date (self,başlangıç_tarihi,bitiş_tarihi):
        bulunan_olaylar = [ ]
        if başlangıç_tarihi>bitiş_tarihi :
            raise InvalidIncidentError ("Başlangıç tarihi yanlış girildi")

        for incident in self.incidents :
            if başlangıç_tarihi <= incident.opened_at <= bitiş_tarihi:
                bulunan_olaylar.append(incident)
        return bulunan_olaylar

    """Olayları raporlayan kodumuz"""
    def get_incident_report(self):
        toplam_olay = len(self.incidents)
        kapanmis_olay = 0
        kapanmamis_olay = 0
        yuksek_oncelikli_olay = 0

        for incident in self.incidents:
            if incident.status == "closed":
                kapanmis_olay += 1
            else:
                kapanmamis_olay += 1
            if incident.priority in ["Yüksek", "Kritik"]:
                yuksek_oncelikli_olay += 1
        rapor = {
        "toplam_olay": toplam_olay,
        "kapanmamış_olay": kapanmamis_olay,
        "kapanmış_olay": kapanmis_olay,
        "yüksek_öncelikli_olay": yuksek_oncelikli_olay,
        "olay_türleri": self.get_incident_statistics()
        }
        return rapor  

    """En son gerçekleşen 3 olayı gösterir"""
    def get_recent_incidents (self,limit= 3):
        if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
            raise InvalidIncidentError("Limit pozitif bir tam sayı olmalıdır!")

        son_olaylar = self.incidents[::-1]
        return son_olaylar[:limit]

    