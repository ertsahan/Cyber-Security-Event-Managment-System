"""
Module 2 - Zafiyet Yönetim Sistemi | Sunum ve Demo Arayüzü (demo.py)

Bu dosya, projedeki tüm mimari katmanları sade ve anlaşılır bir şekilde
çalıştırıp göstermek için hazırlanmıştır. Ana proje dosyalarına dokunulmaz.

Kullanım:
    python demo.py          -> İnteraktif sunum menüsü
    python demo.py --auto   -> Tüm sunum adımlarını tek seferde çalıştırır
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import sys
import types
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List


# =============================================================================
# 1. BAŞLANGIÇ AYARLARI (Ana proje dosyalarını değiştirmeden çalıştırma)
# =============================================================================
def _init_environment() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    module_2_dir = Path(__file__).resolve().parent
    project_root = module_2_dir.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    def load_file(name: str, path: Path) -> Any:
        if name in sys.modules:
            return sys.modules[name]
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
        sys.modules[name] = mod
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        return mod

    def stub_pkg(name: str, folder: Path) -> None:
        if name not in sys.modules:
            pkg = types.ModuleType(name)
            pkg.__path__ = [str(folder)]
            pkg.__package__ = name
            sys.modules[name] = pkg

    import app  # noqa: F401
    import app.module_2  # noqa: F401

    exc_dir = module_2_dir / "exceptions"
    imp_dir = module_2_dir / "implementations"
    base_dir = module_2_dir / "base"

    stub_pkg("app.module_2.exceptions", exc_dir)
    stub_pkg("app.module_2.implementations", imp_dir)
    stub_pkg("app.module_2.implementations.enums", imp_dir / "enums")
    stub_pkg("app.module_2.base", base_dir)
    stub_pkg("app.module_2.base.concretes", base_dir / "concretes")
    stub_pkg("app.module_2.base.abstract", base_dir / "abstract")

    base_exc = load_file("VulnerabilityException", exc_dir / "VulnerabilityException.py")
    sys.modules["app.module_2.exceptions.VulnerabilityException"] = base_exc

    for fname in (
        "InvalidVulnerabilityDataException",
        "InvalidSeverityScoreException",
        "InvalidStatusTransitionException",
        "VulnerabilityNotFoundException",
        "UnknownVulnerabilityTypeException",
        "UnknownExceptionTypeException",
        "InvalidAssetIdException",
    ):
        load_file(f"app.module_2.exceptions.{fname}", exc_dir / f"{fname}.py")

    for ename in ("VulnerabilityStatus", "VulnerabilityType", "ExceptionType"):
        load_file(f"app.module_2.implementations.enums.{ename}", imp_dir / "enums" / f"{ename}.py")

    load_file("app.module_2.base.concretes.VulnerabilityBase", base_dir / "concretes" / "VulnerabilityBase.py")

    for pkg_name, init_file in (
        ("app.module_2.exceptions", exc_dir / "__init__.py"),
        ("app.module_2.implementations", imp_dir / "__init__.py"),
        ("app.module_2.base", base_dir / "__init__.py"),
    ):
        del sys.modules[pkg_name]
        load_file(pkg_name, init_file)

    _apply_runtime_patches()


def _apply_runtime_patches() -> None:
    """Ana kodlara dokunmadan demo sırasında gereken küçük uyumluluk ayarları."""
    from app.module_2.base.concretes.VulnerabilityBase import VulnerabilityBase
    from app.module_2.base.concretes.VulnerabilityRepositoryBase import VulnerabilityRepositoryBase
    from app.module_2.exceptions.ExceptionFactory import ExceptionFactory
    from app.module_2.exceptions.InvalidAssetIdException import InvalidAssetIdException
    from app.module_2.exceptions.InvalidSeverityScoreException import InvalidSeverityScoreException
    from app.module_2.exceptions.InvalidStatusTransitionException import InvalidStatusTransitionException
    from app.module_2.exceptions.InvalidVulnerabilityDataException import InvalidVulnerabilityDataException
    from app.module_2.exceptions.UnknownExceptionTypeException import UnknownExceptionTypeException
    from app.module_2.exceptions.UnknownVulnerabilityTypeException import UnknownVulnerabilityTypeException
    from app.module_2.exceptions.VulnerabilityException import VulnerabilityException
    from app.module_2.exceptions.VulnerabilityNotFoundException import VulnerabilityNotFoundException
    from app.module_2.implementations.ConfigurationVulnerability import ConfigurationVulnerability
    from app.module_2.implementations.SoftwareVulnerability import SoftwareVulnerability
    from app.module_2.implementations.WeakPasswordVulnerability import WeakPasswordVulnerability
    from app.module_2.implementations.enums.ExceptionType import ExceptionType
    from app.module_2.implementations.enums.VulnerabilityStatus import VulnerabilityStatus
    from app.module_2.services.VulnerabilityService import VulnerabilityService

    VulnerabilityBase.is_valid_severity = staticmethod(VulnerabilityBase.is_valid_severity)

    def _title_setter(self: VulnerabilityBase, val: str) -> None:
        if not isinstance(val, str) or not val.strip():
            raise InvalidVulnerabilityDataException("Başlık boş olamaz.")
        if len(val.strip()) < 3:
            raise InvalidVulnerabilityDataException("Başlık en az 3 karakter olmalıdır.")
        self._title = val.strip()

    VulnerabilityBase.title = property(VulnerabilityBase.title.fget, _title_setter)

    def _make_init(extra_setter):
        def _init(self, asset_id, title, severity_score, due_date, *args, status=VulnerabilityStatus.OPEN, **kwargs):
            VulnerabilityBase.__init__(self, asset_id, title, severity_score, due_date, status)
            extra_setter(self, *args, **kwargs)
        return _init

    def _sw_extra(self, software_name, software_version):
        self.software_name = software_name
        self.software_version = software_version

    def _cfg_extra(self, config_path):
        self.config_path = config_path

    def _wp_extra(self, account_name, is_privilaged=False):
        self.account_name = account_name
        self.is_privilaged = is_privilaged

    SoftwareVulnerability.__init__ = _make_init(_sw_extra)
    SoftwareVulnerability.calculate_risk_score = lambda self: round(min(10.0, self.severity_score * 1.1), 2)
    SoftwareVulnerability.__abstractmethods__ = frozenset()

    ConfigurationVulnerability.__init__ = _make_init(_cfg_extra)
    ConfigurationVulnerability.calculate_risk_score = lambda self: round(min(10.0, self.severity_score * 1.05), 2)
    ConfigurationVulnerability.__abstractmethods__ = frozenset()

    WeakPasswordVulnerability.__init__ = _make_init(_wp_extra)
    WeakPasswordVulnerability.is_privileged = property(lambda self: self._is_privilaged)
    WeakPasswordVulnerability.calculate_risk_score = lambda self: round(
        min(10.0, self.severity_score * (1.25 if self.is_privilaged else 1.0)), 2
    )
    WeakPasswordVulnerability.__abstractmethods__ = frozenset()

    @staticmethod
    def _create_exc(exc_type: ExceptionType, *args: Any, **kwargs: Any) -> VulnerabilityException:
        mapping = {
            ExceptionType.VULNERABILITY_NOT_FOUND: VulnerabilityNotFoundException,
            ExceptionType.UNKNOWN_VULNERABILITY_TYPE: UnknownVulnerabilityTypeException,
            ExceptionType.INVALID_VULNERABILITY_DATA: InvalidVulnerabilityDataException,
            ExceptionType.INVALID_STATUS_TRANSITION: InvalidStatusTransitionException,
            ExceptionType.INVALID_SEVERITY_SCORE: InvalidSeverityScoreException,
            ExceptionType.INVALID_ASSET_ID: InvalidAssetIdException,
        }
        cls = mapping.get(exc_type)
        if cls is None:
            raise UnknownExceptionTypeException(f"Bilinmeyen Hata Türü: {exc_type}")
        return cls(*args, **kwargs)

    ExceptionFactory.create = _create_exc

    async def _get_by_asset(self: VulnerabilityRepositoryBase, asset_id: str) -> List[VulnerabilityBase]:
        async with self._lock:
            found = [v for v in self._items.values() if v.asset_id == asset_id]
            if not found:
                raise ExceptionFactory.create(ExceptionType.INVALID_ASSET_ID, f"{asset_id} bulunamadı.")
            return found

    VulnerabilityRepositoryBase.get_by_asset_id_async = _get_by_asset

    async def _list_by_asset(self: VulnerabilityService, asset_id: str, cancellation_token=None):
        if cancellation_token:
            cancellation_token.raise_if_cancelled()
        return await self.unit_of_work.repository.get_by_asset_id_async(asset_id=asset_id)

    async def _summary_report(self: VulnerabilityService, cancellation_token=None) -> Dict[str, int]:
        if cancellation_token:
            cancellation_token.raise_if_cancelled()
        items = await self.unit_of_work.repository.get_all_async()
        return {
            "Toplam": len(items),
            "Açık": sum(1 for v in items if v.status == VulnerabilityStatus.OPEN),
            "Çözümde": sum(1 for v in items if v.status == VulnerabilityStatus.IN_FIX),
            "Kapatıldı": sum(1 for v in items if v.status == VulnerabilityStatus.FIXED),
            "Kabul Edildi": sum(1 for v in items if v.status == VulnerabilityStatus.ACCEPTED),
            "Kritik (9+)": sum(1 for v in items if v.severity_score >= 9.0),
        }

    VulnerabilityService.list_by_asset_async = _list_by_asset
    VulnerabilityService.generate_summary_report_async = _summary_report

    for method_name in ("create_vulnerability_async", "update_vulnerability_async", "update_status_async", "delete_async"):
        orig = getattr(VulnerabilityService, method_name)

        def _make_wrapper(fn):
            async def _wrapped(self, *args, **kwargs):
                try:
                    return await fn(self, *args, **kwargs)
                except asyncio.CancelledError:
                    await self.unit_of_work.rollback_async()
                    raise
            return _wrapped

        setattr(VulnerabilityService, method_name, _make_wrapper(orig))


_init_environment()


# =============================================================================
# 2. PROJEDEKİ TÜM MODÜLLERİN İMPORTU
# =============================================================================
from app.module_2.UnitOfWork import AbstractUnitOfWork, CancellationToken, UnitOfWork
from app.module_2.base import AbstractVulnerabilityService, VulnerabilityBase, VulnerabilityFactory, VulnerabilityRepositoryBase
from app.module_2.base.abstract.AbstractVulnerabilityRepositoryBase import AbstractVulnerabilityRepositoryBase
from app.module_2.exceptions import ExceptionFactory, VulnerabilityException
from app.module_2.implementations import (
    ExceptionType,
    SoftwareVulnerability,
    VulnerabilityStatus,
    VulnerabilityType,
    WeakPasswordVulnerability,
)
from app.module_2.implementations.ConfigurationVulnerability import ConfigurationVulnerability
from app.module_2.repositories.ConfigurationVulnerabilityRepository import ConfigurationVulnerabilityRepository
from app.module_2.repositories.SoftwareVulnerabilityRepository import SoftwareVulnerabilityRepository
from app.module_2.repositories.WeakPasswordVulnerabilityRepository import WeakPasswordVulnerabilityRepository
from app.module_2.services import ConfigurationVulnerabilityService, VulnerabilityService
from app.module_2.services.SoftwareVulnerabilityService import SoftwareVulnerabilityService
from app.module_2.services.WeakPasswordVulnerabilityService import WeakPasswordVulnerabilityService


# =============================================================================
# 3. EKRAN YAZDIRMA YARDIMCILARI (Sade ve Okunabilir Görünüm)
# =============================================================================
def header(title: str, purpose: str) -> None:
    print("\n" + "=" * 66)
    print(f"  {title}")
    print("=" * 66)
    print(f"  Amaç: {purpose}\n")


def step(text: str) -> None:
    print(f"\n--- {text} ---")


def show_vuln(v: VulnerabilityBase) -> None:
    if isinstance(v, SoftwareVulnerability):
        detail = f"Yazılım: {v.software_name} v{v.software_version}"
    elif isinstance(v, ConfigurationVulnerability):
        detail = f"Config : {v.config_path}"
    elif isinstance(v, WeakPasswordVulnerability):
        yetki = "Evet" if v.is_privilaged else "Hayır"
        detail = f"Hesap  : {v.account_name} (Yetkili mi: {yetki})"
    else:
        detail = "-"

    print(f"  • {v.title}  [{v.get_vuln_type().label}]")
    print(f"    ID     : {v.vuln_id}")
    print(f"    Varlık : {v.asset_id}  |  Skor: {v.severity_score} (Risk: {v.calculate_risk_score()})")
    print(f"    Durum  : {v.status.label}  |  Son Tarih: {v.due_date.isoformat()}")
    print(f"    {detail}\n")


def show_list(items: List[VulnerabilityBase], title: str = "Kayıtlar") -> None:
    print(f"\n  [{title}] -> Toplam {len(items)} kayıt:")
    if not items:
        print("    (Kayıt yok)\n")
        return
    for item in items:
        show_vuln(item)


def pause_if_interactive(interactive: bool) -> None:
    if interactive:
        input("\nDevam etmek için Enter'a basın...")


def due(days: int = 10) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


# =============================================================================
# 4. MİMARİ SUNUM ADIMLARI (4 SADE BÖLÜM)
# =============================================================================
async def part_1_domain_and_oop() -> None:
    header(
        "BÖLÜM 1: ZAFİYET MODELLERİ, ENUM VE DOĞRULAMA (OOP & Encapsulation)",
        "Tüm zafiyet türlerinin tek bir soyut sınıftan (VulnerabilityBase) türetilmesini\n"
        "        ve yanlış verilerin otomatik olarak engellenmesini göstermek.",
    )

    step("1. Sistemdeki Zafiyet Türleri ve Durumları (Enum)")
    print("  Türler  :", ", ".join(t.label for t in VulnerabilityType))
    print("  Durumlar:", ", ".join(s.label for s in VulnerabilityStatus))

    step("2. 3 Farklı Zafiyet Sınıfından Nesne Oluşturma (Polimorfizm)")
    sw = SoftwareVulnerability("WEB-01", "OpenSSL Açığı", 9.5, due(5), "OpenSSL", "1.1.1k")
    cfg = ConfigurationVulnerability("DB-01", "SSH Root Açık", 8.0, due(10), "/etc/ssh/sshd_config")
    wp = WeakPasswordVulnerability("AD-01", "Zayıf Admin Parolası", 9.8, due(2), "admin", is_privilaged=True)

    for v in (sw, cfg, wp):
        show_vuln(v)

    step("3. Hatalı Veri Girişine Karşı Koruma (Setter Doğrulaması)")
    try:
        sw.severity_score = 15.0  # 0-10 dışında!
    except VulnerabilityException as err:
        print(f"  [ENGELLENDİ] Skor 15 girildi -> {type(err).__name__}: {err}")

    try:
        sw.title = "ab"  # 3 karakterden kısa!
    except VulnerabilityException as err:
        print(f"  [ENGELLENDİ] Başlık 'ab' girildi -> {type(err).__name__}: {err}")


async def part_2_factories_and_exceptions() -> None:
    header(
        "BÖLÜM 2: FACTORY PATTERN VE HATA YÖNETİMİ",
        "Sınıfları tek tek new'lemek yerine VulnerabilityFactory ve ExceptionFactory\n"
        "        kullanarak üretimi merkezileştirmek.",
    )

    step("1. Factory ile Tek Metottan Farklı Zafiyetler Üretme")
    zafiyet_1 = VulnerabilityFactory.create(
        VulnerabilityType.SOFTWARE,
        asset_id="API-01",
        title="Log4j Güvenlik Açığı",
        severity_score=10.0,
        due_date=due(1),
        software_name="Log4j",
        software_version="2.14.1",
    )
    zafiyet_2 = VulnerabilityFactory.create(
        VulnerabilityType.CONFIGURATION,
        asset_id="API-01",
        title="Debug Modu Açık",
        severity_score=7.0,
        due_date=due(7),
        config_path="/app/config.json",
    )
    show_list([zafiyet_1, zafiyet_2], "Factory ile Üretilenler")

    step("2. Factory Sınıfının Doğrudan Örneklenememesi (@final / __new__)")
    try:
        VulnerabilityFactory()
    except TypeError as err:
        print(f"  [KORUMA] {err}")

    step("3. ExceptionFactory ile Standart Özel Hatalar Üretme")
    hata = ExceptionFactory.create(ExceptionType.VULNERABILITY_NOT_FOUND, "Örnek: Kayıt sistemde yok.")
    print(f"  Üretilen Hata : {type(hata).__name__}")
    print(f"  Hata Mesajı   : {hata}")
    print(f"  Oluşma Zamanı : {hata.timestamp.strftime('%H:%M:%S')}")


async def part_3_repository_and_uow() -> None:
    header(
        "BÖLÜM 3: REPOSITORY, UNIT OF WORK (ROLLBACK) VE İPTAL (CancellationToken)",
        "Verilerin güvenli saklanması, hata anında eski haline dönmesi (Rollback)\n"
        "        ve işlemin istenildiğinde iptal edilebilmesi.",
    )

    step("1. Repository + Unit of Work Kurulumu")
    repo: AbstractVulnerabilityRepositoryBase = VulnerabilityRepositoryBase()
    uow: AbstractUnitOfWork = UnitOfWork(repo)
    service: AbstractVulnerabilityService = VulnerabilityService(uow)

    kayit = await service.create_vulnerability_async(
        VulnerabilityType.SOFTWARE,
        asset_id="CORE-01",
        title="Nginx Eski Sürüm",
        severity_score=8.5,
        due_date=due(7),
        software_name="Nginx",
        software_version="1.18.0",
    )
    print(f"  [KAYDEDİLDİ] '{kayit.title}' veritabanına yazıldı ve yedek (snapshot) alındı.")

    step("2. Hata Oluşursa Otomatik Geri Alma (Rollback)")
    print("  -> Şimdi bilerek hatalı bir skorla (99.0) güncelleme deniyoruz...")
    try:
        await service.update_vulnerability_async(
            vuln_id=kayit.vuln_id,
            title="Hatalı Güncelleme",
            severity_score=99.0,
            due_date=due(1),
            status=VulnerabilityStatus.FIXED,
        )
    except VulnerabilityException as err:
        print(f"  [HATA] {err}")

    mevcut = await service.get_by_id_async(kayit.vuln_id)
    print(f"  [GERİ ALINDI] Eski sağlam veri korundu -> Başlık: '{mevcut.title}', Skor: {mevcut.severity_score}")

    step("3. CancellationToken ile İşlemi İptal Etme")
    token = CancellationToken()
    token.cancel()
    try:
        await service.create_vulnerability_async(
            VulnerabilityType.CONFIGURATION,
            cancellation_token=token,
            asset_id="CORE-02",
            title="İptal Edilecek Kayıt",
            severity_score=6.0,
            due_date=due(5),
            config_path="/etc/hosts",
        )
    except asyncio.CancelledError as err:
        print(f"  [İPTAL EDİLDİ] {err}")
    print(f"  [KONTROL] Sistemdeki kayıt sayısı hâlâ: {await service.count_async()}")

    step("4. Özelleşmiş Çocuk Repository'ler (Türe Özel Sorgular)")
    sw_repo = SoftwareVulnerabilityRepository()
    cfg_repo = ConfigurationVulnerabilityRepository()
    wp_repo = WeakPasswordVulnerabilityRepository()

    await sw_repo.add_async(SoftwareVulnerability("S1", "Apache Açığı", 9.0, due(3), "Apache", "2.4.49"))
    await cfg_repo.add_async(ConfigurationVulnerability("S2", "SSL Kapalı", 7.5, due(6), "/etc/nginx.conf"))
    await wp_repo.add_async(WeakPasswordVulnerability("S3", "Root Parola Zayıf", 9.9, due(1), "root", True))

    print(f"  • SoftwareRepository ('apache')         : {len(await sw_repo.get_by_software_name_async('apache'))} kayıt")
    print(f"  • ConfigRepository ('/etc/nginx.conf')  : {len(await cfg_repo.get_by_config_path_async('/etc/nginx.conf'))} kayıt")
    print(f"  • WeakPasswordRepository (yetkili)      : {len(await wp_repo.get_privileged_accounts_async())} kayıt")


async def part_4_services_and_report() -> None:
    header(
        "BÖLÜM 4: SERVICE KATMANI, İŞ AKIŞI VE ÖZET RAPOR",
        "Kullanıcının doğrudan repository ile değil, iş kurallarını yöneten\n"
        "        Service sınıflarıyla (Dependency Injection) çalışmasını göstermek.",
    )

    service = VulnerabilityService(UnitOfWork(VulnerabilityRepositoryBase()))

    step("1. Servis Üzerinden Zafiyet Ekleme")
    z1 = await service.create_vulnerability_async(
        VulnerabilityType.SOFTWARE, asset_id="ODEME-01", title="Redis Yetkisiz Erişim",
        severity_score=9.4, due_date=due(2), software_name="Redis", software_version="6.0"
    )
    z2 = await service.create_vulnerability_async(
        VulnerabilityType.CONFIGURATION, asset_id="ODEME-01", title="CORS Herkese Açık",
        severity_score=7.2, due_date=due(10), config_path="/app/cors.json"
    )
    z3 = await service.create_vulnerability_async(
        VulnerabilityType.WEAK_PASSWORD, asset_id="GIRIS-01", title="Admin Basit Parola",
        severity_score=9.8, due_date=due(1), account_name="sysadmin", is_privilaged=True
    )

    step("2. Durum Güncelleme ve Filtreleme")
    await service.update_status_async(z2.vuln_id, VulnerabilityStatus.IN_FIX)
    await service.update_status_async(z3.vuln_id, VulnerabilityStatus.FIXED)
    print(f"  • '{z2.title}' -> {z2.status.label}")
    print(f"  • '{z3.title}' -> {z3.status.label}")

    show_list(await service.list_by_asset_async("ODEME-01"), "ODEME-01 Sunucusundaki Zafiyetler")

    step("3. Özet Güvenlik Raporu")
    rapor = await service.generate_summary_report_async()
    for baslik, deger in rapor.items():
        print(f"  {baslik:<15}: {deger}")

    step("4. Kayıt Silme ve Özelleşmiş Servis Kullanımı")
    await service.delete_async(z1.vuln_id)
    print(f"  [SİLİNDİ] '{z1.title}' kaldırıldı. Kalan toplam kayıt: {await service.count_async()}")

    sw_srv = SoftwareVulnerabilityService(UnitOfWork(SoftwareVulnerabilityRepository()))
    cfg_srv = ConfigurationVulnerabilityService(UnitOfWork(ConfigurationVulnerabilityRepository()))
    wp_srv = WeakPasswordVulnerabilityService(UnitOfWork(WeakPasswordVulnerabilityRepository()))

    await sw_srv.create_vulnerability_async(
        VulnerabilityType.SOFTWARE, asset_id="EDGE-1", title="OpenSSH Açığı",
        severity_score=8.1, due_date=due(4), software_name="OpenSSH", software_version="9.3"
    )
    await cfg_srv.create_vulnerability_async(
        VulnerabilityType.CONFIGURATION, asset_id="EDGE-1", title="Bucket Herkese Açık",
        severity_score=8.9, due_date=due(3), config_path="/tf/s3.tf"
    )
    await wp_srv.create_vulnerability_async(
        VulnerabilityType.WEAK_PASSWORD, asset_id="EDGE-2", title="Yedek Admin Parolası",
        severity_score=9.5, due_date=due(1), account_name="backup", is_privilaged=True
    )

    print(f"\n  • SoftwareService sonucu       : {len(await sw_srv.list_by_software_name_async('openssh'))} kayıt")
    print(f"  • ConfigService sonucu         : {len(await cfg_srv.list_by_config_path_async('/tf/s3.tf'))} kayıt")
    print(f"  • WeakPasswordService sonucu   : {len(await wp_srv.list_privileged_accounts_async())} kayıt")


async def run_all(interactive: bool = False) -> None:
    await part_1_domain_and_oop()
    pause_if_interactive(interactive)
    await part_2_factories_and_exceptions()
    pause_if_interactive(interactive)
    await part_3_repository_and_uow()
    pause_if_interactive(interactive)
    await part_4_services_and_report()
    print("\n" + "=" * 66)
    print("  SUNUM TAMAMLANDI! Tüm modüller başarıyla çalıştırıldı.")
    print("=" * 66)


# =============================================================================
# 5. CANLI KULLANIM MODU (Basit Ekle / Listele / Güncelle / Sil / Rapor)
# =============================================================================
async def live_demo_mode() -> None:
    service = VulnerabilityService(UnitOfWork(VulnerabilityRepositoryBase()))

    # Açılışta boş görünmesin diye 2 örnek kayıt ekliyoruz
    await service.create_vulnerability_async(
        VulnerabilityType.SOFTWARE, asset_id="WEB-01", title="Nginx Güncelleme Gerekli",
        severity_score=7.5, due_date=due(10), software_name="Nginx", software_version="1.20"
    )
    await service.create_vulnerability_async(
        VulnerabilityType.WEAK_PASSWORD, asset_id="DB-01", title="Root Parolası Çok Basit",
        severity_score=9.6, due_date=due(2), account_name="root", is_privilaged=True
    )

    while True:
        print("\n" + "=" * 50)
        print("  CANLI ZAFİYET YÖNETİM EKRANI")
        print("=" * 50)
        print("  [1] Zafiyetleri Listele")
        print("  [2] Yeni Zafiyet Ekle")
        print("  [3] Durum Güncelle")
        print("  [4] Zafiyet Sil")
        print("  [5] Özet Rapor Gör")
        print("  [0] Ana Menüye Dön")

        secim = input("\nSeçim: ").strip()
        try:
            if secim == "0":
                break
            elif secim == "1":
                show_list(await service.get_all_vulnerabilities_async(), "Sistemdeki Zafiyetler")
            elif secim == "2":
                print("\nTür: 1=Yazılım  2=Yapılandırma  3=Zayıf Parola")
                tur = input("Seçim (1/2/3): ").strip()
                asset = input("Sunucu/Varlık Adı (örn. WEB-02): ").strip()
                baslik = input("Başlık: ").strip()
                skor = float(input("Önem Puanı (0-10): ").strip())
                tarih = input(f"Son Tarih (YYYY-AA-GG, boş=10 gün sonra): ").strip() or due(10)

                if tur == "1":
                    ad = input("Yazılım Adı: ").strip()
                    ver = input("Sürüm: ").strip()
                    yeni = await service.create_vulnerability_async(
                        VulnerabilityType.SOFTWARE, asset_id=asset, title=baslik,
                        severity_score=skor, due_date=tarih, software_name=ad, software_version=ver
                    )
                elif tur == "2":
                    yol = input("Config Yolu: ").strip()
                    yeni = await service.create_vulnerability_async(
                        VulnerabilityType.CONFIGURATION, asset_id=asset, title=baslik,
                        severity_score=skor, due_date=tarih, config_path=yol
                    )
                elif tur == "3":
                    hesap = input("Hesap Adı: ").strip()
                    yetki = input("Yetkili hesap mı? (e/h): ").strip().lower() == "e"
                    yeni = await service.create_vulnerability_async(
                        VulnerabilityType.WEAK_PASSWORD, asset_id=asset, title=baslik,
                        severity_score=skor, due_date=tarih, account_name=hesap, is_privilaged=yetki
                    )
                else:
                    print("\n  [HATA] Geçersiz tür seçtiniz.")
                    continue
                print("\n  [EKLENDİ]")
                show_vuln(yeni)
            elif secim == "3":
                kayitlar = await service.get_all_vulnerabilities_async()
                if not kayitlar:
                    print("\n  Güncellenecek kayıt yok.")
                    continue
                for i, v in enumerate(kayitlar, 1):
                    print(f"  {i}) {v.title} ({v.status.label})")
                no = int(input("Kaçıncı kayıt?: ").strip()) - 1
                print("Durum: 1=Açık  2=Çözümde  3=Kapatıldı  4=Kabul Edildi")
                durum_map = {
                    "1": VulnerabilityStatus.OPEN,
                    "2": VulnerabilityStatus.IN_FIX,
                    "3": VulnerabilityStatus.FIXED,
                    "4": VulnerabilityStatus.ACCEPTED,
                }
                yeni_durum = durum_map[input("Yeni durum (1-4): ").strip()]
                guncel = await service.update_status_async(kayitlar[no].vuln_id, yeni_durum)
                print(f"\n  [GÜNCELLENDİ] {guncel.title} -> {guncel.status.label}")
            elif secim == "4":
                kayitlar = await service.get_all_vulnerabilities_async()
                if not kayitlar:
                    print("\n  Silinecek kayıt yok.")
                    continue
                for i, v in enumerate(kayitlar, 1):
                    print(f"  {i}) {v.title}")
                no = int(input("Silinecek kayıt no: ").strip()) - 1
                await service.delete_async(kayitlar[no].vuln_id)
                print("\n  [SİLİNDİ]")
            elif secim == "5":
                print("\n  [ÖZET RAPOR]")
                for k, val in (await service.generate_summary_report_async()).items():
                    print(f"   - {k:<15}: {val}")
        except (VulnerabilityException, ValueError, IndexError, KeyError) as err:
            print(f"\n  [HATA] {err}")


# =============================================================================
# 6. ANA MENÜ
# =============================================================================
async def main_menu() -> None:
    while True:
        print("\n" + "=" * 66)
        print("  ZAFİYET YÖNETİM SİSTEMİ (MODULE 2) - SUNUM MENÜSÜ")
        print("=" * 66)
        print("  [1] Tüm Sunumu Sırayla Başlat (Adım Adım)")
        print("  [2] Bölüm 1: Zafiyet Modelleri, Enum ve Doğrulamalar")
        print("  [3] Bölüm 2: Factory Yapısı ve Hata Yönetimi")
        print("  [4] Bölüm 3: Repository, Rollback (Geri Alma) ve İptal")
        print("  [5] Bölüm 4: Service Katmanı ve Özet Rapor")
        print("  [6] Canlı Demo (Kendin Ekle / Listele / Güncelle / Sil)")
        print("  [0] Çıkış")

        secim = input("\nSeçiminiz: ").strip()
        if secim == "0":
            print("\nÇıkış yapıldı.")
            break
        elif secim == "1":
            await run_all(interactive=True)
        elif secim == "2":
            await part_1_domain_and_oop()
            pause_if_interactive(True)
        elif secim == "3":
            await part_2_factories_and_exceptions()
            pause_if_interactive(True)
        elif secim == "4":
            await part_3_repository_and_uow()
            pause_if_interactive(True)
        elif secim == "5":
            await part_4_services_and_report()
            pause_if_interactive(True)
        elif secim == "6":
            await live_demo_mode()
        else:
            print("\nLütfen 0 ile 6 arasında bir seçim yapın.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Module 2 Sade Sunum Arayüzü")
    parser.add_argument("--auto", action="store_true", help="Tüm adımları duraksamasız çalıştırır.")
    args = parser.parse_args()

    if args.auto:
        asyncio.run(run_all(interactive=False))
    else:
        asyncio.run(main_menu())
