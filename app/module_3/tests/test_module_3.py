"""Bu sayfada bi tık fazla AI dan yararlanılmıştır"""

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
from exceptions.IncidentException import IncidentException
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

    def test_load_from_json (self):
        repository = IncidentRepository()
        phishing = PhishingIncident(
                    incident_id=1,
                    asset_id=101,
                    description="Şüpheli e-posta tespit edildi",
                    sender_email="test@example.com",
                    email_subject="Hesabınızı doğrulayın",
                    suspicious_link="https://example.com",
                    has_suspicious_link=True)
        service=IncidentService(repository)
        service.add_incident(phishing)
        service.update_status(phishing,"closed")
        repository.save_to_json("test_incident.json")
        yeni_repository = IncidentRepository()
        """yeni repositoryi jsona kaydedeceğiz"""
        yeni_repository.load_from_json("test_incident.json")
        self.assertEqual(len(yeni_repository.incidents), 1)
        self.assertEqual(yeni_repository.incidents[0].sender_email,"test@example.com")
        self.assertEqual(yeni_repository.incidents[0].status, phishing.status)
        self.assertEqual(yeni_repository.incidents[0].priority, phishing.priority)
        self.assertEqual(yeni_repository.incidents[0].opened_at,phishing.opened_at)    
        self.assertEqual(yeni_repository.incidents[0].closed_at,phishing.closed_at)
    
    """özel hata sınıfının hataların oluşma zamanını doğru kaydedip kaydetmediğine bakan fonksiyon"""
    def test_incident_exception(self):
        hata = IncidentException("Test hatası")
        self.assertEqual(str(hata), "Test hatası")
        self.assertIsInstance(hata.timestamp, datetime)
        """hatanın oluşma zamanını gösteren fonksiyon"""
        self.assertIsInstance(hata.get_timestamp(), str)
        self.assertTrue(hata.get_timestamp())
        hata = IncidentException("Test hatası", "TEST_001")
        self.assertEqual(hata.error_code, "TEST_001")
        varsayilan_hata = IncidentException()
        self.assertEqual(varsayilan_hata.error_code, "GENERAL_ERROR")
        self.assertEqual(hata.to_dict()["error_code"], "TEST_001")
    """Özel hata sınıfların kalıtım kontrol fonksiyonu"""
    def test_exception_inheritance(self):
        self.assertTrue(issubclass(IncidentNotFoundError, IncidentException))
        self.assertTrue(issubclass(InvalidIncidentError, IncidentException))
        self.assertTrue(issubclass(IncidentAlreadyClosedError, IncidentException))

    def test_exception_error_codes(self):
        self.assertEqual(IncidentNotFoundError().error_code, "INCIDENT_NOT_FOUND")
        self.assertEqual(IncidentAlreadyClosedError().error_code, "INCIDENT_ALREADY_CLOSED")
        self.assertEqual(InvalidIncidentError().error_code, "INVALID_INCIDENT_ERROR")

    def test_duplicate_incident_id(self):
        repository = IncidentRepository()
        service = IncidentService(repository)

        phishing1 = PhishingIncident(
        incident_id=1,
        asset_id=101,
        description="Birinci olay",
        sender_email="test@example.com",
        email_subject="Test",
        suspicious_link="https://example.com",
        has_suspicious_link=True)

        phishing2 = PhishingIncident(
        incident_id=1,
        asset_id=102,
        description="İkinci olay",
        sender_email="test2@example.com",
        email_subject="Test 2",
        suspicious_link="https://example.org",
        has_suspicious_link=True)
        print("Mevcut olaylar:", repository.incidents)
        service.add_incident(phishing1)

        with self.assertRaises(InvalidIncidentError):
            service.add_incident(phishing2)

    """yükleme işleminği test eden fonksiyon"""
    def test_load_all_incident_types(self):
        repository=IncidentRepository()

        phising=PhishingIncident(incident_id=201,
        asset_id=301,
        description="Oltalama testi",
        sender_email="test@example.com",
        email_subject="Test maili",
        suspicious_link="https://test.com",
        has_suspicious_link=True)

        malware = MalwareIncident(incident_id=202,
        asset_id=302,
        description="Zararlı yazılım testi",
        file_hash="abc123",
        malware_name="TestMalware",
        threat_level=ThreatLevelStatus.HIGH)

        unauthorized = UnauthorizedAccessIncident(incident_id=203,
        asset_id=303,
        description="Yetkisiz erişim testi",
        username="test_user",
        ip_address="192.168.1.10",
        attempt_count=3,
        is_authorized=False,
        access_time=datetime(2026, 1, 1, 12, 0, 0))

        repository.add_incident(phising)
        repository.add_incident(malware)
        repository.add_incident(unauthorized)
        repository.save_to_json("test_all_incidents.json")

        yeni_repository=IncidentRepository()
        yeni_repository.load_from_json("test_all_incidents.json")
        
        self.assertEqual(len(yeni_repository.incidents),3)
        """burda yeni repositorylerin doğru sınıf mı olduğuna bakılıyor"""
        self.assertIsInstance(yeni_repository.incidents[0], PhishingIncident)
        self.assertIsInstance(yeni_repository.incidents[1], MalwareIncident)
        self.assertIsInstance(yeni_repository.incidents[2], UnauthorizedAccessIncident)
        self.assertEqual(yeni_repository.incidents[1].threat_level,ThreatLevelStatus.HIGH)
        self.assertEqual(yeni_repository.incidents[2].access_time,datetime(2026, 1, 1, 12, 0, 0))
    def test_invalid_status(self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        malware = MalwareIncident(
        incident_id=20,
        asset_id=120,
        description="Zararlı yazılım tespit edildi",
        file_hash="abc123",
        malware_name="trojan",
        threat_level=ThreatLevelStatus.HIGH)
        service.add_incident(malware)
        with self.assertRaises(InvalidIncidentError):
            service.update_status(malware, "beklemede")
    """olayın kapanış süresini test eden fonksiyon"""
    def test_calculate_average_closure_time(self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        olay1 = PhishingIncident(
        incident_id=101,
        asset_id=201,
        description="Test olayı",
        sender_email="test@example.com",
        email_subject="Test başlığı",
        suspicious_link="https://test.com",
        has_suspicious_link=True)
        service.add_incident(olay1)
        olay1._opened_at = datetime(2026, 1, 1, 10, 0, 0)
        olay1._closed_at = datetime(2026, 1, 1, 11, 0, 0)
        olay1.status = "closed"
        ortalama = service.calculate_average_closure_time()
        self.assertEqual(ortalama, 3600)
    """kapanmış olay testi"""
    def test_average_closure_time_without_closed_incidents(self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        ortalama = service.calculate_average_closure_time()
        self.assertEqual(ortalama, 0)

    """Repository için test fonksiyonu """
    def test_delete_nonexistent_incident(self):
        repository = IncidentRepository()
        """Sistemde olmayan id yi buraya ekliyip test ediyoruz"""
        with self.assertRaises(IncidentNotFoundError):
            repository.delete_incident(999)

    """Olayın listeye eklenipp eklenmediğine bakıyoruz"""
    def test_get_all_incidents(self):
        repository = IncidentRepository()

        olay = PhishingIncident(
        incident_id=301,
        asset_id=401,
        description="Test olayı",
        sender_email="test@example.com",
        email_subject="Test",
        suspicious_link="https://test.com",
        has_suspicious_link=True)
        repository.add_incident(olay)
        sonuc = repository.get_all_incidents()
        self.assertEqual(len(sonuc), 1)
        self.assertIs(sonuc[0], olay)    

    """Duruma göre filitreleme testi"""
    def test_get_incidents_by_status(self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        olay = PhishingIncident(
        incident_id=501,
        asset_id=601,
        description="Filtreleme testi",
        sender_email="test@example.com",
        email_subject="Test",
        suspicious_link="https://test.com",
        has_suspicious_link=True)
        service.add_incident(olay)
        service.update_status(olay, "investigating")
        sonuc = service.get_incidents_by_status("investigating")
        self.assertEqual(len(sonuc), 1)
        self.assertIs(sonuc[0], olay)

    """Önceliğe göre filitreleme testi"""
    def test_get_incident_by_priority (self):
        repository = IncidentRepository()
        service = IncidentService (repository)
        """Oltalama saldırısı örneği"""
        olay = PhishingIncident (
            incident_id=502,
            asset_id=602,
            description="öncelik tesi",
            sender_email="test@example.com",
            email_subject="Test",
            suspicious_link="https://test.com",
            has_suspicious_link=True)

        olay.priority = olay.calculate_priority()
        service.add_incident (olay)
        sonuc =service.get_incident_by_priority("Yüksek")
        self.assertEqual(len(sonuc),1)#olayın uzunluğunu doğrular
        self.assertEqual(sonuc[0],olay)#ilk terimin olay olup olmadığını kontrol eder
    """Olay tarihi filitreleme testi"""
    def test_get_incident_by_date (self):
        repository = IncidentRepository()
        service = IncidentService(repository)
        """yetkisiz erişim örneği"""
        olay=UnauthorizedAccessIncident(
           incident_id=601,
           asset_id = 701,
           description="Verilen tarihler arası olay filitreleme testi",
           username="test_user",
           ip_address="192.168.1.10",
           attempt_count=3,
           is_authorized=False,
           access_time=datetime(2026,5,15,12,0,0))
        olay._opened_at=datetime(2026,5,15,12,0,0)
        service.add_incident(olay)
        başlangıç=datetime(2026,1,1)
        bitiş=datetime(2026,12,31)
        sonuc= service.get_incident_by_date(başlangıç,bitiş)
        self.assertEqual(len(sonuc),1)
        self.assertIs(sonuc[0],olay)

    """test_get_incident_by_date i test eden test"""
    def test_invalid_date_range(self):
        repository = IncidentRepository()
        service= IncidentService(repository)
        başlangıç=datetime(2026,12,31)
        bitis=datetime(2026,1,1)
        """yanlış tarih girerse hata verecek yer"""
        with self.assertRaises(InvalidIncidentError):
            service.get_incident_by_date(başlangıç,bitis)

    """aynı ıd li olay eklenmememesi için test"""
    def test_add_duplacete_incident(self):
        repository = IncidentRepository()
        malware1 = MalwareIncident(incident_id=1,
        asset_id=101,
        description="İlk zararlı yazılım",
        file_hash="ABC123",
        malware_name="Trojan",
        threat_level=ThreatLevelStatus.HIGH)

        malware2 =MalwareIncident(incident_id=1,
        asset_id=102,
        description="İkinci zararlı yazılım",
        file_hash="XYZ456",
        malware_name="Worm",
        threat_level=ThreatLevelStatus.CRITICAL)
        repository.add_incident(malware1)

        with self.assertRaises(ValueError):
            repository.add_incident(malware2)
        self.assertEqual(len(repository.incidents),1)

    """Repositorye yanlış türede veri gönderilince hata almamak için test suınıfı"""
    def test_repository_invalid_incidnt(self):
        repository = IncidentRepository()

        with self.assertRaises(ValueError):
            repository.add_incident("Deneme")

        self.assertEqual(len(repository.incidents),0)


    """Get_recent_incidents test fonksiyonu"""
    def test_get_recent_incidents(self):
        repository = IncidentRepository()

        malware1 = MalwareIncident(
        incident_id=1,
        asset_id=101,
        description="İlk olay",
        file_hash="ABC123",
        malware_name="Trojan",
        threat_level=ThreatLevelStatus.HIGH)

        malware2 = MalwareIncident(
        incident_id=2,
        asset_id=102,
        description="İkinci olay",
        file_hash="XYZ456",
        malware_name="Worm",
        threat_level=ThreatLevelStatus.CRITICAL)

        repository.add_incident(malware1)
        repository.add_incident(malware2)
        service = IncidentService(repository)
        son_olaylar = service.get_recent_incidents(1)
        self.assertEqual(len(son_olaylar), 1)
        self.assertEqual(son_olaylar[0].incident_id, 2)
    """Burda olayların aynı derece de önceliği varsa daha önemlisini belikrliyoruz"""
    def test_get_incidents_by_priorty_order(self):
        repository = IncidentRepository()
        olay1 = MalwareIncident(
        incident_id=1,
        asset_id=101,
        description="Kritik zararlı yazılım",
        file_hash="ABC123",
        malware_name="Trojan",
        threat_level=ThreatLevelStatus.CRITICAL)

        olay2 = PhishingIncident(incident_id=2,
        asset_id=102,
        description="Şüpheli e_posta",
        sender_email="test@example.com",
        email_subject="Test",
        suspicious_link="https://example.com",
        has_suspicious_link=True)

        repository.add_incident(olay1)
        repository.add_incident(olay2)
        service=IncidentService(repository)
        sıralı_olaylar = service.get_incidents_by_priority_order()
        self.assertEqual(sıralı_olaylar[0].incident_id,1)
        self.assertEqual(sıralı_olaylar[1].incident_id,2)

