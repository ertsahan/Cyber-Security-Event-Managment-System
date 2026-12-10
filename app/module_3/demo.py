from implementations.MalwareIncident import MalwareIncident
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from implementations.PhishingIncident import PhishingIncident
from implementations.UnauthorizedAccessIncident import UnauthorizedAccessIncident
from services.IncidentService import IncidentService
from repositories.IncidentRepository import IncidentRepository
from exceptions.IncidentAlreadyClosedError import IncidentAlreadyClosedError
from exceptions.IncidentNotFoundError import IncidentNotFoundError
from exceptions.InvalidIncidentError import InvalidIncidentError
from datetime import datetime

malware = MalwareIncident(incident_id=1,
    asset_id=101,
    description="Zararlı yazılım tespit edildi",
    file_hash="ABC123",
    malware_name="Trojan",
    threat_level=ThreatLevelStatus.CRITICAL)

phishing = PhishingIncident(
    incident_id=2,
    asset_id=102,
    description="Şüpheli e-posta bulundu",
    sender_email="saldirgan@deneme.com",
    email_subject="Hesabınızı doğrulayın",
    suspicious_link="https://deneme.com",
    has_suspicious_link=True
)

unauthorized = UnauthorizedAccessIncident (
    incident_id=3,
    asset_id=103,
    description="Yetkisiz erişim denemesi",
    username="test_user",
    ip_address="192.168.1.1",
    attempt_count=1,
    is_authorized=False,
    access_time=datetime.now()
)
unauthorized.priority = unauthorized.calculate_priority()

print("Phishing Olayı:")
print(phishing.get_details())

print("Öncelik:", phishing.calculate_priority())
print("Gönderen:", phishing.sender_email)
print("Şüpheli bağlantı:", phishing.suspicious_link)

print(malware.calculate_priority())
print(malware.get_details())

malware.threat_level = ThreatLevelStatus.CRITICAL

print(malware.calculate_priority())
print(malware.priority)

print(unauthorized.ip_address)

print(unauthorized.get_details())
print("Öncelik:", unauthorized.calculate_priority())

repository = IncidentRepository()
service = IncidentService(repository)

service.add_incident(malware)
service.add_incident(phishing)
service.add_incident(unauthorized)

print(len(service.incidents))

print("Malware önceliği:", service.calculate_priority(malware))
print("Phishing önceliği:", service.calculate_priority(phishing))
print("Unauthorized önceliği:", service.calculate_priority(unauthorized))

print(service.update_status(malware, "investigating"))
print(malware.status)

try:
    service.update_status(malware, "closed")
    print("Olay kapatıldı:", malware.status)

    service.update_status(malware, "investigating")

except IncidentAlreadyClosedError as hata:
    print("Hata yakalandı:", hata)


print("Açık olaylar:")

for incident in service.get_open_incidents():
    print(incident.get_details())

print(service.get_incident_statistics())


phishing = PhishingIncident(
    incident_id=4,
    asset_id=101,
    description="Şüpheli e-posta tespit edildi",
    sender_email="test@example.com",
    email_subject="Hesabınızı doğrulayın",
    suspicious_link="http://example.com",
    has_suspicious_link=True
)
phishing.priority = service.calculate_priority(phishing)
service.add_incident(phishing)
print("Olay sayısı:", len(service.incidents))

print("Olay istatistikleri:", service.get_incident_statistics())

repository.save_to_json("incidents.json")
print("Olaylar JSON dosyasına kaydedildi.")

repository.load_from_json("incidents.json")
print("Aynı liste mi?:", service.incidents is repository.incidents)

print("JSON'dan yüklenen olaylar:")
for olay in repository.get_all_incidents():
    print(olay.to_dict())

print("Yüklenen olay sayısı:", len(repository.get_all_incidents()))
print("Ortalama kapanış süresi:", service.calculate_average_closure_time(), "saniye")

print("Yüklenen olay istatistikleri:")
print(service.get_incident_statistics())
try:
    print(repository.delete_incident(999))
except IncidentNotFoundError as hata:
    print("Hata yakalandı:", hata)

try :
    print(service.add_incident("cuma"))
except InvalidIncidentError as hata :
    print("hata yakalandı:",  hata)
print("========")
print("\nOLAY DURUMLARI")
for incident in service.incidents:
    print(incident.incident_id, incident.status)
rapor = service.get_incident_report()
print("GENEL OLAY RAPORU")
for baslik, bilgi in rapor.items():
    print(baslik, ":", bilgi)

print("\nOLAY ÖNCELİKLERİ")
for incident in service.incidents:
    print(incident.incident_id, incident.priority)

print("\nSON EKLENEN OLAYLAR")

son_olaylar = service.get_recent_incidents(2)

for olay in son_olaylar:
    print(olay.get_details())

print("========")

print("\nSIRALAMA ÖNCESİ:")
for incident in service.incidents:
    print(incident.incident_id, incident.priority)

print("\nÖNCELİĞE GÖRE SIRALANMIŞ OLAYLAR")

sirali_olaylar = service.get_incidents_by_priority_order()

for olay in sirali_olaylar:
    print(
        "ID:", olay.incident_id,
        "| Öncelik:", olay.priority,
        "| Tür:", type(olay).__name__
    )