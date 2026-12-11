import sys # Sistem üzerinde işlemler yapmak için kullanılan bir kütüphanedir.
import unittest # Unit test yapmak için kullanılan bir kütüphanedir.
from pathlib import Path # Dosya path i çekmek için kullan bir kütüphanedir
from unittest import IsolatedAsyncioTestCase

# unit test dosyasının daha rahat çalışması için eklenmiştir. ( Yoksa hata veriyor )
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.module_2.UnitOfWork.concrete.UnitOfWork import UnitOfWork
from app.module_2.base.concretes.VulnerabilityFactory import VulnerabilityFactory
from app.module_2.base.concretes.VulnerabilityRepositoryBase import VulnerabilityRepositoryBase
from app.module_2.exceptions.InvalidSeverityScoreException import InvalidSeverityScoreException
from app.module_2.exceptions.VulnerabilityNotFoundException import VulnerabilityNotFoundException
from app.module_2.implementations.ConfigurationVulnerability import ConfigurationVulnerability
from app.module_2.implementations.SoftwareVulnerability import SoftwareVulnerability
from app.module_2.implementations.WeakPasswordVulnerability import WeakPasswordVulnerability
from app.module_2.implementations.enums.VulnerabilityStatus import VulnerabilityStatus
from app.module_2.implementations.enums.VulnerabilityType import VulnerabilityType
from app.module_2.services.VulnerabilityService import VulnerabilityService


class TestModule2(IsolatedAsyncioTestCase):
    def setUp(self):
        self.repository = VulnerabilityRepositoryBase()
        self.unit_of_work = UnitOfWork(self.repository)
        self.service = VulnerabilityService(self.unit_of_work)

    # Yazılım zafiyeti oluşturma testi
    def test_software_vulnerability_creation(self):
        vuln = SoftwareVulnerability(
            asset_id="ASSET-1",
            title="Eski OpenSSL Sürümü",
            severity_score=8.5,
            due_date="2026-12-31",
            software_name="OpenSSL",
            software_version="1.1.1",
        )
        self.assertEqual(vuln.asset_id, "ASSET-1")
        self.assertEqual(vuln.title, "Eski OpenSSL Sürümü")
        self.assertEqual(vuln.severity_score, 8.5)
        self.assertEqual(vuln.software_name, "OpenSSL")
        self.assertEqual(vuln.status, VulnerabilityStatus.OPEN)

    # Yapılandırma zafiyeti oluşturma testi
    def test_configuration_vulnerability_creation(self):
        vuln = ConfigurationVulnerability(
            asset_id="ASSET-2",
            title="SSH Root Girişi Açık",
            severity_score=7.0,
            due_date="2026-12-31",
            config_path="/etc/ssh/sshd_config",
        )
        self.assertEqual(vuln.config_path, "/etc/ssh/sshd_config")
        self.assertEqual(vuln.get_vuln_type(), VulnerabilityType.CONFIGURATION)

    # Zayıf parola zafiyeti oluşturma testi
    def test_weak_password_vulnerability_creation(self):
        vuln = WeakPasswordVulnerability(
            asset_id="ASSET-3",
            title="Varsayılan Admin Parolası",
            severity_score=8.0,
            due_date="2026-12-31",
            account_name="admin",
            is_privilaged=True,
        )
        self.assertEqual(vuln.account_name, "admin")
        self.assertTrue(vuln.is_privilaged)
        self.assertGreater(vuln.calculate_risk_score(), 0)

    # 0-10 aralığı dışındaki önem puanında hata fırlatıyor mu testi
    def test_invalid_severity_score(self):
        with self.assertRaises(InvalidSeverityScoreException):
            SoftwareVulnerability(
                asset_id="ASSET-1",
                title="Geçersiz Skor Testi",
                severity_score=15.0,
                due_date="2026-12-31",
                software_name="Nginx",
                software_version="1.18",
            )

    # VulnerabilityFactory doğru nesneyi üretiyor mu testi
    def test_factory_create(self):
        vuln = VulnerabilityFactory.create(
            VulnerabilityType.SOFTWARE,
            asset_id="ASSET-4",
            title="Güncel Olmayan Apache",
            severity_score=6.5,
            due_date="2026-12-31",
            software_name="Apache",
            software_version="2.4.49",
        )
        self.assertIsInstance(vuln, SoftwareVulnerability)

    # Service üzerinden zafiyet ekleme ve ID ile getirme testi
    async def test_service_create_and_get(self):
        created = await self.service.create_vulnerability_async(
            VulnerabilityType.SOFTWARE,
            asset_id="ASSET-5",
            title="Log4j Zafiyeti",
            severity_score=9.5,
            due_date="2026-12-31",
            software_name="Log4j",
            software_version="2.14.1",
        )
        found = await self.service.get_by_id_async(created.vuln_id)
        self.assertEqual(found.vuln_id, created.vuln_id)
        self.assertEqual(found.title, "Log4j Zafiyeti")

    # Zafiyet durumunu güncelleme testi
    async def test_service_update_status(self):
        created = await self.service.create_vulnerability_async(
            VulnerabilityType.CONFIGURATION,
            asset_id="ASSET-6",
            title="Güvenlik Duvarı Kural Hatası",
            severity_score=7.5,
            due_date="2026-12-31",
            config_path="/etc/ufw/ufw.conf",
        )
        updated = await self.service.update_status_async(created.vuln_id, VulnerabilityStatus.FIXED)
        self.assertEqual(updated.status, VulnerabilityStatus.FIXED)

    # Zafiyet silme testi
    async def test_service_delete(self):
        created = await self.service.create_vulnerability_async(
            VulnerabilityType.WEAK_PASSWORD,
            asset_id="ASSET-7",
            title="Zayıf Veritabanı Parolası",
            severity_score=8.0,
            due_date="2026-12-31",
            account_name="db_user",
            is_privilaged=False,
        )
        await self.service.delete_async(created.vuln_id)
        with self.assertRaises(VulnerabilityNotFoundException):
            await self.service.get_by_id_async(created.vuln_id)


if __name__ == "__main__":
    unittest.main()
