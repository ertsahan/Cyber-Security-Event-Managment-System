"""
MODULE 3 - SİBER OLAY YÖNETİM SİSTEMİ
Sunum demosu
Bu dosyada Module 3 kapsamında geliştirilen olay sınıfları,
Service ve Repository katmanları örnek bir senaryo üzerinden kullanılır.
"""

from __future__ import annotations

import importlib
import sys
import types
from datetime import datetime
from pathlib import Path


def _configure_environment() -> Path:
    """
    Hem `python app/module_3/demo.py` hem de `python -m app.module_3.demo`
    çalıştırmalarında import ve döngüsel bağımlılık (circular import) sorunlarını önler.
    """
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    module_3_dir = Path(__file__).resolve().parent
    project_root = module_3_dir.parent.parent

    for path in (project_root, module_3_dir):
        path_str = str(path)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)

    import app  # noqa: F401
    import app.module_3  # noqa: F401

    package_dirs = {
        "base": module_3_dir / "base",
        "exceptions": module_3_dir / "exceptions",
        "implementations": module_3_dir / "implementations",
        "implementations.enums": module_3_dir / "implementations" / "enums",
        "repositories": module_3_dir / "repositories",
        "services": module_3_dir / "services",
    }

    for short_pkg, folder in package_dirs.items():
        full_pkg = f"app.module_3.{short_pkg}"
        if full_pkg not in sys.modules:
            pkg = types.ModuleType(full_pkg)
            pkg.__path__ = [str(folder)]
            pkg.__package__ = full_pkg
            sys.modules[full_pkg] = pkg
        sys.modules.setdefault(short_pkg, sys.modules[full_pkg])

    ordered_modules = (
        "base.IncidentBase",
        "exceptions.IncidentException",
        "exceptions.IncidentAlreadyClosedError",
        "exceptions.IncidentNotFoundError",
        "exceptions.InvalidIncidentError",
        "implementations.enums.ThreatLevelStatus",
        "implementations.enums.IncidentType",
        "implementations.MalwareIncident",
        "implementations.PhishingIncident",
        "implementations.UnauthorizedAccessIncident",
        "repositories.IncidentRepository",
        "services.IncidentService",
    )

    for rel_mod in ordered_modules:
        full_mod = f"app.module_3.{rel_mod}"
        mod = sys.modules.get(full_mod) or sys.modules.get(rel_mod)
        if mod is None:
            mod = importlib.import_module(full_mod)
        sys.modules[full_mod] = mod
        sys.modules[rel_mod] = mod

    return project_root


PROJECT_ROOT = _configure_environment()

from app.module_3.exceptions.IncidentAlreadyClosedError import IncidentAlreadyClosedError
from app.module_3.exceptions.IncidentNotFoundError import IncidentNotFoundError
from app.module_3.exceptions.InvalidIncidentError import InvalidIncidentError
from app.module_3.implementations.MalwareIncident import MalwareIncident
from app.module_3.implementations.PhishingIncident import PhishingIncident
from app.module_3.implementations.UnauthorizedAccessIncident import UnauthorizedAccessIncident
from app.module_3.implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from app.module_3.repositories.IncidentRepository import IncidentRepository
from app.module_3.services.IncidentService import IncidentService


def _print_banner(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main() -> None:
    _print_banner("SİBER OLAY YÖNETİM SİSTEMİ - MODULE 3")

    # 1. Olay nesnelerinin oluşturulması
    print("\n[1] OLAYLARIN OLUŞTURULMASI")

    malware = MalwareIncident(
        incident_id=1,
        asset_id=101,
        description="Zararlı yazılım tespit edildi",
        file_hash="ABC123",
        malware_name="Trojan",
        threat_level=ThreatLevelStatus.CRITICAL,
    )

    phishing = PhishingIncident(
        incident_id=2,
        asset_id=102,
        description="Şüpheli e-posta bulundu",
        sender_email="saldirgan@deneme.com",
        email_subject="Hesabınızı doğrulayın",
        suspicious_link="https://deneme.com",
        has_suspicious_link=True,
    )

    unauthorized = UnauthorizedAccessIncident(
        incident_id=3,
        asset_id=103,
        description="Yetkisiz erişim denemesi",
        username="test_user",
        ip_address="192.168.1.1",
        attempt_count=1,
        is_authorized=False,
        access_time=datetime.now(),
    )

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

    for olay in (malware, phishing, unauthorized):
        service.add_incident(olay)

    print("Sisteme eklenen olay sayısı:", len(service.incidents))

    print("\nService üzerinden öncelik hesaplama:")
    print("Malware önceliği:", service.calculate_priority(malware))
    print("Phishing önceliği:", service.calculate_priority(phishing))
    print("Unauthorized önceliği:", service.calculate_priority(unauthorized))

    # 4. Olay durumunun güncellenmesi ve özel hata kontrolü
    print("\n[4] OLAY DURUMUNUN GÜNCELLENMESİ")

    print("Malware olayının yeni durumu:", service.update_status(malware, "investigating"))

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

    yeni_phishing = PhishingIncident(
        incident_id=4,
        asset_id=101,
        description="Şüpheli e-posta tespit edildi",
        sender_email="test@example.com",
        email_subject="Hesabınızı doğrulayın",
        suspicious_link="http://example.com",
        has_suspicious_link=True,
    )

    service.calculate_priority(yeni_phishing)
    service.add_incident(yeni_phishing)

    print("Yeni olay eklendi.")
    print("Toplam olay sayısı:", len(service.incidents))
    print("Olay türlerine göre istatistikler:")
    print(service.get_incident_statistics())

    # 7. Olayların JSON dosyasına kaydedilmesi ve tekrar yüklenmesi
    print("\n[7] JSON KAYIT VE YÜKLEME İŞLEMLERİ")

    json_path = PROJECT_ROOT / "incidents.json"
    repository.save_to_json(str(json_path))
    print(f"Olaylar {json_path.name} dosyasına kaydedildi.")

    repository.load_from_json(str(json_path))

    print("\nJSON dosyasından yüklenen olaylar:")
    for olay in repository.get_all_incidents():
        print(olay.to_dict())

    print("Yüklenen olay sayısı:", len(repository.get_all_incidents()))

    # 8. Ortalama kapanış süresi ve istatistikler
    print("\n[8] ORTALAMA KAPANIŞ SÜRESİ VE İSTATİSTİKLER")

    ortalama_sure = service.calculate_average_closure_time()
    print(f"Ortalama kapanış süresi: {ortalama_sure:.6f} saniye")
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

    for olay in service.get_recent_incidents(2):
        print(olay.get_details())

    # 13. Olayların önceliğe göre sıralanması
    print("\n[13] ÖNCELİĞE GÖRE SIRALANMIŞ OLAYLAR")

    for olay in service.get_incidents_by_priority_order():
        print(
            "ID:", olay.incident_id,
            "| Öncelik:", olay.priority,
            "| Tür:", type(olay).__name__,
        )

    _print_banner("MODULE 3 DEMOSU TAMAMLANDI")


if __name__ == "__main__":
    main()
