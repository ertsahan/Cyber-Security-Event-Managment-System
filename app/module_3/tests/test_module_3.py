import os
from implementations.PhishingIncident import PhishingIncident
from implementations.UnauthorizedAccessIncident import UnauthorizedAccessIncident
from implementations.MalwareIncident import MalwareIncident
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from datetime import datetime
from repositories.IncidentRepository import IncidentRepository
from services.IncidentService import IncidentService
from exceptions.IncidentNotFoundError import IncidentNotFoundError
from exceptions.IncidentAlreadyClosedError import IncidentAlreadyClosedError
from exceptions.InvalidIncidentError import InvalidIncidentError
import unittest
"""Test snııfımız"""
class TestIncident (unittest.TestCase):
    """phising olayı test fonksiyonumuz"""
    def test_phishing_incident(self):
        phishing = PhishingIncident(
            incident_id=1,
            asset_id=101,
            description="Şüpheli e-posta tespit edildi",
            sender_email="test@example.com",
            email_subject="Hesabınızı doğrulayın",
            suspicious_link="https://example.com",
            has_suspicious_link=True)
        """değerlerin birbirine eşit olup olmadığına bakıyoruz"""
        self.assertEqual(phishing.incident_id, 1) 
        self.assertEqual(phishing.sender_email, "test@example.com")
        balık = phishing.calculate_priority()
        self.assertIsNotNone(balık)
        balık=phishing.calculate_priority()
        self.assertIsNotNone(balık)    
        detay = phishing.get_details()
        self.assertIsNotNone(detay)
        self.assertEqual(phishing.description, "Şüpheli e-posta tespit edildi")

    """malware olayı test fonksiyonumuz"""
    def test_malware_incident(self):
        malware =MalwareIncident(
            incident_id =2,
            asset_id=102,
            description="zararlı yazılım tespit edildi",
            file_hash="abc123",
            malware_name="trojan",
            threat_level=ThreatLevelStatus.HIGH)
        """değerlerin birbirine eşit olup olmadığına bakıyoruz"""
        self.assertEqual(malware.incident_id,2)
        self.assertEqual(malware.malware_name,"trojan")
        threat_level=ThreatLevelStatus.HIGH
        self.assertEqual(malware.threat_level, ThreatLevelStatus.HIGH)

    """unauthorized olayı test fonksiyonumuz"""
    def test_unauthorized_access_incident(self):
        unauthorized = UnauthorizedAccessIncident(
            incident_id=3,
            asset_id=103,
            description="yetkisiz erişim bulundu",
            username="admin",
            ip_address="192.168.1.50",
            attempt_count=5,
            is_authorized=False,
            access_time=datetime.now())
        """değerlerin birbirine eşit olup olmadığına bakıyoruz"""
        self.assertEqual(unauthorized.incident_id,3)
        self.assertEqual(unauthorized.username,"admin")
        self.assertEqual(unauthorized.attempt_count,5)
        self.assertFalse(unauthorized.is_authorized)
        access=unauthorized.access_time
        self.assertIsNotNone(access)
        self.assertTrue(isinstance(unauthorized.access_time, datetime))

    """olaylar saklanıyormu saklanmıyoru onun testini yapan fonksiyon"""
    def test_add_incident (self):
        repository = IncidentRepository ()
        service=IncidentService(repository)
        phishing=PhishingIncident(
            incident_id=1,
            asset_id=101,
            description="Şüpheli e-posta tespit edildi",
            sender_email="test@example.com",
            email_subject="Hesabınızı doğrulayın",
            suspicious_link="https://example.com",
            has_suspicious_link=True)
        service.add_incident(phishing)
        self.assertIn(phishing,repository.incidents )
    """Öncelik seviyesi fonksiyonunu test eden fonksiyon"""
    def test_calculate_priority(self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        malware = MalwareIncident(
            incident_id=10,
            asset_id=110,
            description="Zararlı yazılım tespit edildi",
            file_hash="abc123",
            malware_name="trojan",
            threat_level=ThreatLevelStatus.HIGH)
        oncelik = service.calculate_priority(malware)
        self.assertIsNotNone(oncelik)

    """olayların durum güncellemelerini test eden fonksiyon"""
    def test_update_status(self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        malware = MalwareIncident(
                    incident_id=10,
                    asset_id=110,
                    description="Zararlı yazılım tespit edildi",
                    file_hash="abc123",
                    malware_name="trojan",
                    threat_level=ThreatLevelStatus.HIGH)
        service.add_incident(malware)
        service.update_status(malware, "investigating")
        self.assertEqual(malware.status,"investigating")
        service.update_status(malware, "closed")
        with self.assertRaises(IncidentAlreadyClosedError):
            service.update_status(malware, "investigating")
    """Sistemde olmayan bi hatayı ararken hata vermesini test eder"""
    def  test_incident_not_found(self):
        repository = IncidentRepository()

        with self.assertRaises(IncidentNotFoundError):
            repository.get_incident_by_id(999)
    
    def test_invalid_incident(self):
        repository = IncidentRepository()
        service = IncidentService(repository)

        with self.assertRaises(InvalidIncidentError):
            service.add_incident(123)

    """dosyanın kaydedilip kaydedilmediğini kontrol eden fonksiyon"""
    def test_save_to_json(self):
        repository = IncidentRepository()
        phishing = PhishingIncident(
            incident_id=1,
            asset_id=101,
            description="Şüpheli e-posta tespit edildi",
            sender_email="test@example.com",
            email_subject="Hesabınızı doğrulayın",
            suspicious_link="https://example.com",
            has_suspicious_link=True)
        repository.add_incident(phishing)
        repository.save_to_json("test_incident.json")
        self.assertTrue(os.path.exists("test_incident.json"))
        self.assertEqual(len(repository.incidents),1)