from implementations.MalwareIncident import MalwareIncident
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from implementations.PhishingIncident import PhishingIncident
from app.module_3.implementations.enums.UnauthorizedAccessIncident  import UnauthorizedAccessIncident
import datetime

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
    attempt_count=5,
    is_authorized=False,
    access_time=datetime.now()
)
print("Phishing Olayı:")
print(phishing.get_details())

print("Öncelik:", phishing.calculate_priority())
print("Gönderen:", phishing.sender_email)
print("Şüpheli bağlantı:", phishing.suspicious_link)

print(malware.calculate_priority())
print(malware.get_details())

malware.threat_level = ThreatLevelStatus.HIGH

print(malware.calculate_priority())
print(malware.priority)