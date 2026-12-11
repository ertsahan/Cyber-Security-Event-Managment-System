"""
MODULE 3 - SİBER OLAY YÖNETİM SİSTEMİ
Sunum demosu
Bu dosyada Module 3 kapsamında geliştirilen olay sınıfları,
Service ve Repository katmanları örnek bir senaryo üzerinden kullanılır.
"""
#AI tarafından biraz düzenleme yaptım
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


print("\n" + "=" * 60)
print("SİBER OLAY YÖNETİM SİSTEMİ - MODULE 3")
print("=" * 60)


# 1. Olay nesnelerinin oluşturulması
print("\n[1] OLAYLARIN OLUŞTURULMASI")

malware = MalwareIncident(
    incident_id=1,
    asset_id=101,
    description="Zararlı yazılım tespit edildi",
    file_hash="ABC123",
    malware_name="Trojan",
    threat_level=ThreatLevelStatus.CRITICAL
)

phishing = PhishingIncident(
    incident_id=2,
    asset_id=102,
    description="Şüpheli e-posta bulundu",
    sender_email="saldirgan@deneme.com",
    email_subject="Hesabınızı doğrulayın",
    suspicious_link="https://deneme.com",
    has_suspicious_link=True
)

unauthorized = UnauthorizedAccessIncident(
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


# 2. Olayların detaylarının ve önceliklerinin gösterilmesi
print("\n[2] OLAY DETAYLARI VE ÖNCELİKLERİ")

print("\nPhishing Olayı:")
print(phishing.get_details())
print("Öncelik:", phishing.calculate_priority())
print("Gönderen:", phishing.sender_email)
print("Şüpheli bağlantı:", phishing.suspicious_link)

print("\nMalware Olayı:")
print(malware.get_details())
print("Öncelik:", malware.calculate_priority())
print("Tehdit seviyesi:", malware.threat_level)

print("\nYetkisiz Erişim Olayı:")
print(unauthorized.get_details())
print("IP adresi:", unauthorized.ip_address)
print("Öncelik:", unauthorized.calculate_priority())


# 3. Repository ve Service katmanlarının oluşturulması
print("\n[3] REPOSITORY VE SERVICE KATMANLARI")

repository = IncidentRepository()
service = IncidentService(repository)

service.add_incident(malware)
service.add_incident(phishing)
service.add_incident(unauthorized)

print("Sisteme eklenen olay sayısı:", len(service.incidents))

print("\nService üzerinden öncelik hesaplama:")
print("Malware önceliği:", service.calculate_priority(malware))
print("Phishing önceliği:", service.calculate_priority(phishing))
print("Unauthorized önceliği:", service.calculate_priority(unauthorized))


# 4. Olay durumunun güncellenmesi ve özel hata kontrolü
print("\n[4] OLAY DURUMUNUN GÜNCELLENMESİ")

print("Malware olayının yeni durumu:",
      service.update_status(malware, "investigating"))

try:
    service.update_status(malware, "closed")
    print("Olay kapatıldı:", malware.status)

    # Kapatılmış olayı tekrar güncellemeyi deneyerek özel hata kontrolü yapılır.
    service.update_status(malware, "investigating")

except IncidentAlreadyClosedError as hata:
    print("Beklenen hata yakalandı:", hata)


# 5. Açık olayların listelenmesi
print("\n[5] AÇIK OLAYLAR")

for incident in service.get_open_incidents():
    print(incident.get_details())


# 6. Yeni bir Phishing olayı eklenmesi
print("\n[6] YENİ OLAY EKLENMESİ")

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

print("Yeni olay eklendi.")
print("Toplam olay sayısı:", len(service.incidents))
print("Olay türlerine göre istatistikler:")
print(service.get_incident_statistics())


# 7. Olayların JSON dosyasına kaydedilmesi ve tekrar yüklenmesi
print("\n[7] JSON KAYIT VE YÜKLEME İŞLEMLERİ")

repository.save_to_json("incidents.json")
print("Olaylar incidents.json dosyasına kaydedildi.")

repository.load_from_json("incidents.json")

print("\nJSON dosyasından yüklenen olaylar:")
for olay in repository.get_all_incidents():
    print(olay.to_dict())

print("Yüklenen olay sayısı:", len(repository.get_all_incidents()))


# 8. Ortalama kapanış süresi ve istatistikler
print("\n[8] ORTALAMA KAPANIŞ SÜRESİ VE İSTATİSTİKLER")

print(
    "Ortalama kapanış süresi:",
    service.calculate_average_closure_time(),
    "saniye"
)

print("Yüklenen olay istatistikleri:")
print(service.get_incident_statistics())


# 9. Hata kontrolleri
print("\n[9] HATA KONTROLLERİ")

try:
    repository.delete_incident(999)
except IncidentNotFoundError as hata:
    print("Olmayan olay silinmek istendiğinde yakalanan hata:", hata)

try:
    service.add_incident("cuma")
except InvalidIncidentError as hata:
    print("Geçersiz türde olay eklenmek istendiğinde yakalanan hata:", hata)


# 10. Olay durumlarının ve genel raporun gösterilmesi
print("\n[10] OLAY DURUMLARI")

for incident in service.incidents:
    print(incident.incident_id, incident.status)

rapor = service.get_incident_report()

print("\nGENEL OLAY RAPORU")
for baslik, bilgi in rapor.items():
    print(baslik, ":", bilgi)


# 11. Olay önceliklerinin gösterilmesi
print("\n[11] OLAY ÖNCELİKLERİ")

for incident in service.incidents:
    print(incident.incident_id, incident.priority)


# 12. Son eklenen olayların gösterilmesi
print("\n[12] SON EKLENEN OLAYLAR")

son_olaylar = service.get_recent_incidents(2)

for olay in son_olaylar:
    print(olay.get_details())


# 13. Olayların önceliğe göre sıralanması
print("\n[13] ÖNCELİĞE GÖRE SIRALANMIŞ OLAYLAR")

sirali_olaylar = service.get_incidents_by_priority_order()

for olay in sirali_olaylar:
    print(
        "ID:", olay.incident_id,
        "| Öncelik:", olay.priority,
        "| Tür:", type(olay).__name__
    )


print("\n" + "=" * 60)
print("MODULE 3 DEMOSU TAMAMLANDI")
print("=" * 60)
