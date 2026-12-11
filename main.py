"""
Siber Güvenlik Olay Yönetim Sistemi - Ortak Entegrasyon ve Sunum Dosyası (main.py)

Bu dosya; mevcut modül kodlarına ve mimarisine dokunmadan:
  - Modül 1: Varlık Yönetimi (app/module_1)
  - Modül 2: Zafiyet Yönetimi (app/module_2)
  - Modül 3: Olay Yönetimi (app/module_3)
modüllerini tek bir ortak iş akışında birleştirir.

Kullanım:
    python main.py          -> İnteraktif sunum ve canlı yönetim menüsü
    python main.py --auto   -> 3 modülün ortak uçtan uca senaryosunu tek seferde çalıştırır
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import sys
import types
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional


# =============================================================================
# 1. ORTAM HAZIRLAMA (Mevcut modül dosyalarını değiştirmeden yükleme)
# =============================================================================
def _load_module_from_file(name: str, path: Path, source_override: Optional[str] = None) -> Any:
    if name in sys.modules:
        return sys.modules[name]
    if source_override is None:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
        sys.modules[name] = mod
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        return mod

    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    mod.__package__ = name.rpartition(".")[0]
    sys.modules[name] = mod
    exec(compile(source_override, str(path), "exec"), mod.__dict__)
    return mod


def _stub_package(name: str, folder: Path) -> types.ModuleType:
    if name in sys.modules:
        return sys.modules[name]
    pkg = types.ModuleType(name)
    pkg.__path__ = [str(folder)]
    pkg.__package__ = name
    sys.modules[name] = pkg
    return pkg


def _resolve_conflict_markers(raw_text: str) -> str:
    """Module 3 içindeki çözümlenmemiş merge işaretlerini bellekte temizler."""
    lines: List[str] = []
    mode = "normal"
    for line in raw_text.splitlines(keepends=True):
        if line.startswith("<<<<<<<"):
            mode = "skip_head"
            continue
        if line.startswith("======="):
            mode = "keep_branch"
            continue
        if line.startswith(">>>>>>>"):
            mode = "normal"
            continue
        if mode in ("normal", "keep_branch"):
            lines.append(line)
    return "".join(lines)


def _bootstrap_module_2(project_root: Path) -> None:
    module_2_dir = project_root / "app" / "module_2"
    exc_dir = module_2_dir / "exceptions"
    imp_dir = module_2_dir / "implementations"
    base_dir = module_2_dir / "base"

    _stub_package("app.module_2.exceptions", exc_dir)
    _stub_package("app.module_2.implementations", imp_dir)
    _stub_package("app.module_2.implementations.enums", imp_dir / "enums")
    _stub_package("app.module_2.base", base_dir)
    _stub_package("app.module_2.base.concretes", base_dir / "concretes")
    _stub_package("app.module_2.base.abstract", base_dir / "abstract")

    base_exc = _load_module_from_file("VulnerabilityException", exc_dir / "VulnerabilityException.py")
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
        _load_module_from_file(f"app.module_2.exceptions.{fname}", exc_dir / f"{fname}.py")

    for ename in ("VulnerabilityStatus", "VulnerabilityType", "ExceptionType"):
        _load_module_from_file(f"app.module_2.implementations.enums.{ename}", imp_dir / "enums" / f"{ename}.py")

    _load_module_from_file("app.module_2.base.concretes.VulnerabilityBase", base_dir / "concretes" / "VulnerabilityBase.py")

    for pkg_name, init_file in (
        ("app.module_2.exceptions", exc_dir / "__init__.py"),
        ("app.module_2.implementations", imp_dir / "__init__.py"),
        ("app.module_2.base", base_dir / "__init__.py"),
    ):
        sys.modules.pop(pkg_name, None)
        _load_module_from_file(pkg_name, init_file)

    # Çalışma zamanı uyumluluk ayarları (orijinal dosyaları değiştirmeden)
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

    def _make_init(extra_setter: Any) -> Any:
        def _init(self: Any, asset_id: str, title: str, severity_score: float, due_date: Any, *args: Any, status: Any = VulnerabilityStatus.OPEN, **kwargs: Any) -> None:
            VulnerabilityBase.__init__(self, asset_id, title, severity_score, due_date, status)
            extra_setter(self, *args, **kwargs)
        return _init

    def _sw_extra(self: Any, software_name: str, software_version: str) -> None:
        self.software_name = software_name
        self.software_version = software_version

    def _cfg_extra(self: Any, config_path: str) -> None:
        self.config_path = config_path

    def _wp_extra(self: Any, account_name: str, is_privilaged: bool = False) -> None:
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

    async def _list_by_asset(self: VulnerabilityService, asset_id: str, cancellation_token: Any = None) -> List[VulnerabilityBase]:
        if cancellation_token:
            cancellation_token.raise_if_cancelled()
        return await self.unit_of_work.repository.get_by_asset_id_async(asset_id=asset_id)

    async def _summary_report(self: VulnerabilityService, cancellation_token: Any = None) -> Dict[str, int]:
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

        def _make_wrapper(fn: Any) -> Any:
            async def _wrapped(self: Any, *args: Any, **kwargs: Any) -> Any:
                try:
                    return await fn(self, *args, **kwargs)
                except asyncio.CancelledError:
                    await self.unit_of_work.rollback_async()
                    raise
            return _wrapped

        setattr(VulnerabilityService, method_name, _make_wrapper(orig))


def _bootstrap_module_3(project_root: Path) -> None:
    module_3_dir = project_root / "app" / "module_3"
    if str(module_3_dir) not in sys.path:
        sys.path.insert(0, str(module_3_dir))

    # Module 3 içindeki hem göreceli (..implementations) hem mutlak (from base...) importları eşle
    pkg_map = {
        "base": module_3_dir / "base",
        "exceptions": module_3_dir / "exceptions",
        "implementations": module_3_dir / "implementations",
        "implementations.enums": module_3_dir / "implementations" / "enums",
        "repositories": module_3_dir / "repositories",
        "services": module_3_dir / "services",
    }
    for short_name, folder in pkg_map.items():
        full_name = f"app.module_3.{short_name}"
        pkg = _stub_package(full_name, folder)
        sys.modules[short_name] = pkg

    def load_both(rel_mod: str, file_path: Path, source_override: Optional[str] = None) -> Any:
        full_name = f"app.module_3.{rel_mod}"
        mod = _load_module_from_file(full_name, file_path, source_override=source_override)
        sys.modules[rel_mod] = mod
        return mod

    load_both("base.IncidentBase", module_3_dir / "base" / "IncidentBase.py")

    for exc_name in ("IncidentAlreadyClosedError", "IncidentNotFoundError", "InvalidIncidentError"):
        load_both(f"exceptions.{exc_name}", module_3_dir / "exceptions" / f"{exc_name}.py")

    load_both("implementations.enums.ThreatLevelStatus", module_3_dir / "implementations" / "enums" / "ThreatLevelStatus.py")
    load_both("implementations.enums.IncidentType", module_3_dir / "implementations" / "enums" / "IncidentType.py")
    load_both("implementations.MalwareIncident", module_3_dir / "implementations" / "MalwareIncident.py")
    load_both("implementations.PhishingIncident", module_3_dir / "implementations" / "PhishingIncident.py")

    ua_path = module_3_dir / "implementations" / "UnauthorizedAccessIncident.py"
    ua_clean_src = _resolve_conflict_markers(ua_path.read_text(encoding="utf-8"))
    load_both("implementations.UnauthorizedAccessIncident", ua_path, source_override=ua_clean_src)

    load_both("repositories.IncidentRepository", module_3_dir / "repositories" / "IncidentRepository.py")
    load_both("services.IncidentService", module_3_dir / "services" / "IncidentService.py")


def init_environment() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    project_root = Path(__file__).resolve().parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    import app  # noqa: F401
    import app.module_2  # noqa: F401
    import app.module_3  # noqa: F401

    _bootstrap_module_2(project_root)
    _bootstrap_module_3(project_root)


init_environment()


# =============================================================================
# 2. ÜÇ MODÜLÜN ORTAK İMPORTLARI
# =============================================================================
# Modül 1: Varlık Yönetimi
from app.module_1.base.asset_base import AssetBase
from app.module_1.implementations.network_device_asset import NetworkDeviceAsset
from app.module_1.implementations.server_asset import ServerAsset
from app.module_1.implementations.workstation_asset import WorkstationAsset
from app.module_1.repositories.asset_repository import AssetRepository
from app.module_1.services.asset_service import AssetService

# Modül 2: Zafiyet Yönetimi
from app.module_2.UnitOfWork import CancellationToken, UnitOfWork
from app.module_2.base.concretes.VulnerabilityBase import VulnerabilityBase
from app.module_2.base.concretes.VulnerabilityRepositoryBase import VulnerabilityRepositoryBase
from app.module_2.exceptions import VulnerabilityException
from app.module_2.implementations.enums.VulnerabilityStatus import VulnerabilityStatus
from app.module_2.implementations.enums.VulnerabilityType import VulnerabilityType
from app.module_2.services.VulnerabilityService import VulnerabilityService

# Modül 3: Olay Yönetimi
from app.module_3.base.IncidentBase import IncidentBase
from app.module_3.exceptions.IncidentAlreadyClosedError import IncidentAlreadyClosedError
from app.module_3.exceptions.IncidentNotFoundError import IncidentNotFoundError
from app.module_3.exceptions.InvalidIncidentError import InvalidIncidentError
from app.module_3.implementations.MalwareIncident import MalwareIncident
from app.module_3.implementations.PhishingIncident import PhishingIncident
from app.module_3.implementations.UnauthorizedAccessIncident import UnauthorizedAccessIncident
from app.module_3.implementations.enums.ThreatLevelStatus import ThreatLevelStatus
from app.module_3.repositories.IncidentRepository import IncidentRepository
from app.module_3.services.IncidentService import IncidentService


# =============================================================================
# 3. ORTAK ENTEGRASYON KATMANI (3 MODÜLÜ BİRLİKTE YÖNETEN YAPI)
# =============================================================================
class SecurityOperationsCenter:
    """
    Varlık (Modül 1), Zafiyet (Modül 2) ve Olay (Modül 3) servislerini
    ortak iş kurallarıyla koordine eden merkezi yönetim sınıfı.
    """

    def __init__(self) -> None:
        # Modül 1 kurulumu
        self.asset_repo = AssetRepository()
        self.asset_service = AssetService(self.asset_repo)

        # Modül 2 kurulumu (Repository + UnitOfWork + Service)
        self.vuln_repo = VulnerabilityRepositoryBase()
        self.vuln_uow = UnitOfWork(self.vuln_repo)
        self.vuln_service = VulnerabilityService(self.vuln_uow)

        # Modül 3 kurulumu
        self.incident_repo = IncidentRepository()
        self.incident_service = IncidentService(self.incident_repo)

    # --- Ortak İş Kuralı 1: Varlık doğrulamalı zafiyet kaydı ---
    async def register_vulnerability(
        self,
        asset_id: int,
        vuln_type: VulnerabilityType,
        title: str,
        severity_score: float,
        due_date: str,
        cancellation_token: Optional[CancellationToken] = None,
        **extra_fields: Any,
    ) -> VulnerabilityBase:
        # Kural: Sistemde kayıtlı olmayan varlık için zafiyet açılamaz!
        asset = self.asset_service.get_asset(asset_id)
        if asset.status == "retired":
            raise ValueError(f"Kullanımdan kaldırılmış varlığa ({asset.name}) zafiyet açılamaz.")

        return await self.vuln_service.create_vulnerability_async(
            vuln_type,
            cancellation_token=cancellation_token,
            asset_id=str(asset.asset_id),
            title=title,
            severity_score=severity_score,
            due_date=due_date,
            **extra_fields,
        )

    # --- Ortak İş Kuralı 2: Varlık doğrulamalı olay kaydı + birleşik öncelik ---
    async def report_incident(self, incident: IncidentBase) -> Dict[str, Any]:
        if not isinstance(incident, IncidentBase):
            raise InvalidIncidentError("Geçersiz olay nesnesi.")

        # Kural: Olay yalnızca envanterde kayıtlı bir varlık üzerinde açılabilir
        asset = self.asset_service.get_asset(incident.asset_id)

        self.incident_service.add_incident(incident)
        base_priority = self.incident_service.calculate_priority(incident)

        vulns = await self.get_asset_vulnerabilities(asset.asset_id)
        open_vulns = [v for v in vulns if v.status in (VulnerabilityStatus.OPEN, VulnerabilityStatus.IN_FIX)]
        max_vuln_risk = max((v.calculate_risk_score() for v in open_vulns), default=0.0)

        combined_priority = self._escalate_priority(base_priority, asset.criticality, max_vuln_risk)
        return {
            "incident": incident,
            "asset": asset,
            "base_priority": base_priority,
            "combined_priority": combined_priority,
            "open_vuln_count": len(open_vulns),
            "max_vuln_risk": max_vuln_risk,
        }

    @staticmethod
    def _escalate_priority(base_priority: str, asset_criticality: str, max_vuln_risk: float) -> str:
        levels = ["Düşük", "Orta", "Yüksek", "Kritik"]
        idx = levels.index(base_priority) if base_priority in levels else 1
        if asset_criticality == "high" and idx < len(levels) - 1:
            idx += 1
        if max_vuln_risk >= 9.0 and idx < len(levels) - 1:
            idx += 1
        return levels[idx]

    async def get_asset_vulnerabilities(self, asset_id: int) -> List[VulnerabilityBase]:
        try:
            return await self.vuln_service.list_by_asset_async(str(asset_id))
        except VulnerabilityException:
            return []

    def get_asset_incidents(self, asset_id: int) -> List[IncidentBase]:
        return [inc for inc in self.incident_repo.get_all_incidents() if inc.asset_id == asset_id]

    # --- Ortak İş Kuralı 3: Müdahale ve otomatik varlık izolasyonu / kapatma ---
    async def respond_and_contain(
        self,
        incident_id: int,
        isolate_if_critical: bool = True,
        fix_related_vulns: bool = False,
    ) -> Dict[str, Any]:
        incident = self.incident_repo.get_incident_by_id(incident_id)
        asset = self.asset_service.get_asset(incident.asset_id)
        priority = incident.priority or self.incident_service.calculate_priority(incident)

        isolated_now = False
        if isolate_if_critical and (priority in ("Yüksek", "Kritik") or asset.criticality == "high"):
            if asset.status == "active":
                self.asset_service.isolate_asset(asset.asset_id)
                isolated_now = True

        if incident.status == "new":
            self.incident_service.update_status(incident, "investigating")
        if incident.status == "investigating":
            self.incident_service.update_status(incident, "contained")

        fixed_vulns: List[VulnerabilityBase] = []
        if fix_related_vulns:
            for vuln in await self.get_asset_vulnerabilities(asset.asset_id):
                if vuln.status in (VulnerabilityStatus.OPEN, VulnerabilityStatus.IN_FIX):
                    await self.vuln_service.update_status_async(vuln.vuln_id, VulnerabilityStatus.FIXED)
                    fixed_vulns.append(vuln)

        return {
            "incident": incident,
            "asset": asset,
            "isolated_now": isolated_now,
            "fixed_vulns": fixed_vulns,
        }

    def close_incident(self, incident_id: int) -> IncidentBase:
        incident = self.incident_repo.get_incident_by_id(incident_id)
        self.incident_service.update_status(incident, "closed")
        return incident

    async def build_unified_report(self) -> Dict[str, Any]:
        assets = self.asset_service.list_assets()
        vuln_summary = await self.vuln_service.generate_summary_report_async()
        inc_stats = self.incident_service.get_incident_statistics()
        open_incidents = self.incident_service.get_open_incidents()
        avg_close = self.incident_service.calculate_average_closure_time()

        asset_rows: List[Dict[str, Any]] = []
        for asset in assets:
            vulns = await self.get_asset_vulnerabilities(asset.asset_id)
            incidents = self.get_asset_incidents(asset.asset_id)
            asset_rows.append(
                {
                    "asset": asset,
                    "risk_score": asset.calcute_risk_score(),
                    "vulns": vulns,
                    "open_vulns": sum(1 for v in vulns if v.status != VulnerabilityStatus.FIXED),
                    "incidents": incidents,
                    "open_incidents": sum(1 for i in incidents if i.status != "closed"),
                }
            )

        return {
            "asset_rows": asset_rows,
            "vuln_summary": vuln_summary,
            "incident_stats": inc_stats,
            "open_incident_count": len(open_incidents),
            "avg_closure_seconds": round(avg_close, 4),
        }


# =============================================================================
# 4. EKRAN ÇIKTI YARDIMCILARI
# =============================================================================
def due(days: int = 7) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def banner(title: str, subtitle: str = "") -> None:
    print("\n" + "=" * 72)
    print(f"  {title}")
    print("=" * 72)
    if subtitle:
        print(f"  {subtitle}\n")


def step(title: str) -> None:
    print(f"\n--- {title} ---")


def pause(interactive: bool) -> None:
    if interactive:
        input("\nDevam etmek için Enter'a basın...")


def print_asset(asset: AssetBase) -> None:
    extra = ""
    if isinstance(asset, ServerAsset):
        extra = f"OS: {asset.operating_system}"
    elif isinstance(asset, WorkstationAsset):
        extra = f"Kullanıcı: {asset.username}"
    elif isinstance(asset, NetworkDeviceAsset):
        extra = f"Port: {asset.port_count}"
    print(
        f"  [Varlık #{asset.asset_id}] {asset.name} ({asset.get_asset_type()}) | "
        f"IP: {asset.ip_address} | Birim: {asset.owner_unit} | "
        f"Kritiklik: {asset.criticality} | Durum: {asset.status} | "
        f"Risk: {asset.calcute_risk_score()} | {extra}"
    )


def print_vuln(vuln: VulnerabilityBase) -> None:
    print(
        f"  [Zafiyet {vuln.vuln_id[:13]}...] Varlık #{vuln.asset_id} | {vuln.title} "
        f"[{vuln.get_vuln_type().label}] | Skor: {vuln.severity_score} "
        f"(Risk: {vuln.calculate_risk_score()}) | Durum: {vuln.status.label}"
    )


def print_incident(incident: IncidentBase) -> None:
    print(
        f"  [Olay #{incident.incident_id}] Varlık #{incident.asset_id} | "
        f"{type(incident).__name__} | Açıklama: {incident.description} | "
        f"Öncelik: {incident.priority or '-'} | Durum: {incident.status}"
    )


async def show_unified_dashboard(soc: SecurityOperationsCenter) -> None:
    report = await soc.build_unified_report()
    banner("ORTAK GÜVENLİK PANOSU (MODÜL 1 + MODÜL 2 + MODÜL 3)")

    step("Varlık Bazlı Korelasyon Özeti")
    if not report["asset_rows"]:
        print("  Sistemde henüz varlık yok.")
    for row in report["asset_rows"]:
        a: AssetBase = row["asset"]
        print(
            f"  • #{a.asset_id:<3} {a.name:<22} | Tür: {a.get_asset_type():<11} | "
            f"Durum: {a.status:<8} | Risk: {row['risk_score']:<3} | "
            f"Açık Zafiyet: {row['open_vulns']}/{len(row['vulns'])} | "
            f"Açık Olay: {row['open_incidents']}/{len(row['incidents'])}"
        )

    step("Zafiyet Özeti (Modül 2)")
    for k, v in report["vuln_summary"].items():
        print(f"  {k:<15}: {v}")

    step("Olay İstatistikleri (Modül 3)")
    print(f"  Açık Olay Sayısı      : {report['open_incident_count']}")
    print(f"  Ortalama Kapatma (sn) : {report['avg_closure_seconds']}")
    for k, v in report["incident_stats"].items():
        print(f"  {k:<28}: {v}")


async def seed_demo_data(soc: SecurityOperationsCenter) -> None:
    """Canlı kullanım öncesi örnek veri yükler."""
    if soc.asset_service.list_assets():
        return

    soc.asset_service.add_asset(
        ServerAsset(101, "Ödeme Sunucusu", "10.10.1.10", "Finans", "high", "Ubuntu 24.04")
    )
    soc.asset_service.add_asset(
        WorkstationAsset(102, "İK Bilgisayarı", "10.10.2.45", "İK", "medium", "ayse.yilmaz")
    )
    soc.asset_service.add_asset(
        NetworkDeviceAsset(103, "Merkez Switch", "10.10.0.1", "Altyapı", "high", 48)
    )

    await soc.register_vulnerability(
        101, VulnerabilityType.SOFTWARE, "OpenSSL Kritik Açık", 9.4, due(3),
        software_name="OpenSSL", software_version="1.1.1k",
    )
    await soc.register_vulnerability(
        103, VulnerabilityType.WEAK_PASSWORD, "Switch Varsayılan Parola", 9.6, due(1),
        account_name="admin", is_privilaged=True,
    )

    await soc.report_incident(
        MalwareIncident(1, 101, "Ödeme sunucusunda fidye yazılımı şüphesi", "SHA256-99AA", "LockBit", ThreatLevelStatus.CRITICAL)
    )
    await soc.report_incident(
        PhishingIncident(2, 102, "İK personeline sahte fatura maili", "saldirgan@sahte.com", "Acil Fatura", "https://sahte.com/login", True)
    )


# =============================================================================
# 5. SUNUM SENARYOSU (3 MODÜLÜN ORTAK UÇTAN UCA AKIŞI)
# =============================================================================
async def run_integrated_presentation(interactive: bool = False) -> None:
    soc = SecurityOperationsCenter()

    banner(
        "ADIM 1: VARLIK ENVANTERİ OLUŞTURMA (MODÜL 1)",
        "Farklı varlık sınıflarının (Server, Workstation, NetworkDevice) oluşturulması ve polimorfik risk hesabı.",
    )
    srv = ServerAsset(101, "Ana Veritabanı", "192.168.10.10", "IT", "high", "Linux")
    ws = WorkstationAsset(102, "Muhasebe PC-1", "192.168.20.15", "Muhasebe", "medium", "ahmet.kaya")
    net = NetworkDeviceAsset(103, "Omurga Firewall", "192.168.1.1", "Ağ", "high", 24)

    for asset in (srv, ws, net):
        soc.asset_service.add_asset(asset)
        print_asset(asset)

    pause(interactive)

    banner(
        "ADIM 2: VARLIKLARA ZAFİYET TANIMLAMA VE DOĞRULAMA (MODÜL 1 + MODÜL 2)",
        "Kayıtlı varlıklara Factory + UnitOfWork ile zafiyet açılması, olmayan varlığın reddedilmesi.",
    )
    v1 = await soc.register_vulnerability(
        101, VulnerabilityType.SOFTWARE, "PostgreSQL Yetki Yükseltme", 9.2, due(4),
        software_name="PostgreSQL", software_version="14.2",
    )
    v2 = await soc.register_vulnerability(
        102, VulnerabilityType.CONFIGURATION, "SMB İmzalama Kapalı", 7.1, due(10),
        config_path="C:/Windows/System32/smb.conf",
    )
    v3 = await soc.register_vulnerability(
        103, VulnerabilityType.WEAK_PASSWORD, "Admin Basit Parola", 9.8, due(1),
        account_name="netadmin", is_privilaged=True,
    )
    for v in (v1, v2, v3):
        print_vuln(v)

    step("Ortak İş Kuralı Kontrolü: Olmayan Varlığa (#999) Zafiyet Açma Denemesi")
    try:
        await soc.register_vulnerability(
            999, VulnerabilityType.SOFTWARE, "Hayali Zafiyet", 5.0, due(5),
            software_name="App", software_version="1.0",
        )
    except ValueError as err:
        print(f"  [ENGELLENDİ] {err}")

    pause(interactive)

    banner(
        "ADIM 3: GÜVENLİK OLAYI VE BİRLEŞİK ÖNCELİK HESABI (MODÜL 1 + 2 + 3)",
        "Olay önceliğinin varlık kritikliği ve zafiyet riski ile birlikte yükseltilmesi.",
    )
    inc_malware = MalwareIncident(
        1, 101, "Veritabanı sunucusunda şüpheli süreç tespit edildi", "HASH-FF01", "Trojan.Dropper", ThreatLevelStatus.HIGH
    )
    inc_phishing = PhishingIncident(
        2, 102, "Kullanıcıya sahte banka bağlantısı geldi", "alert@fake-bank.com", "Hesap Askıda", "https://fake-bank.com", True
    )
    inc_unauth = UnauthorizedAccessIncident(
        3, 103, "Firewall yönetici paneline brute-force denemesi", "netadmin", "185.22.14.9", 8, False, datetime.now()
    )

    for inc in (inc_malware, inc_phishing, inc_unauth):
        result = await soc.report_incident(inc)
        print_incident(inc)
        print(
            f"     -> Modül 3 Öncelik: {result['base_priority']} | "
            f"Varlık Kritikliği: {result['asset'].criticality} | "
            f"Max Zafiyet Riski: {result['max_vuln_risk']} => "
            f"BİRLEŞİK ÖNCELİK: {result['combined_priority']}"
        )

    pause(interactive)

    banner(
        "ADIM 4: MÜDAHALE, VARLIK İZOLASYONU VE KAPATMA (3 MODÜL ORTAK AKIŞ)",
        "Kritik olayda varlığın izole edilmesi, zafiyetin çözülmesi ve olayın kapatılması.",
    )
    print("  İzolasyon öncesi Veritabanı Risk Puanı:", soc.asset_service.calcute_asset_risk(101))
    res = await soc.respond_and_contain(incident_id=1, isolate_if_critical=True, fix_related_vulns=True)
    print(f"  Varlık izole edildi mi? : {'Evet' if res['isolated_now'] else 'Hayır'} (Yeni durum: {res['asset'].status})")
    print("  İzolasyon sonrası Veritabanı Risk Puanı:", soc.asset_service.calcute_asset_risk(101))
    print(f"  Kapatılan zafiyet sayısı: {len(res['fixed_vulns'])}")
    print(f"  Olay #1 durumu          : {res['incident'].status}")

    soc.close_incident(1)
    print(f"  Olay #1 son durum       : {soc.incident_repo.get_incident_by_id(1).status}")

    # Kapatılan olaya müdahale edilememesi (Modül 3 Exception)
    try:
        soc.incident_service.update_status(inc_malware, "investigating")
    except IncidentAlreadyClosedError as err:
        print(f"  [KORUMA - Modül 3] Kapatılmış olay değiştirilemedi: {err}")

    # Müdahale sonrası izole varlığın tekrar aktif edilmesi (Modül 1)
    soc.asset_service.restore_asset(101)
    print(f"  [KURTARMA - Modül 1] Varlık #101 tekrar aktif edildi (Durum: {srv.status})")

    pause(interactive)

    banner(
        "ADIM 5: HATA YÖNETİMİ, ROLLBACK VE İPTAL (MODÜL 2 UNIT OF WORK)",
        "Hatalı güncellemede verilerin korunması ve CancellationToken ile işlem iptali.",
    )
    try:
        await soc.vuln_service.update_vulnerability_async(
            v2.vuln_id, "Bozuk Güncelleme", 99.0, due(2), VulnerabilityStatus.FIXED
        )
    except VulnerabilityException as err:
        print(f"  [ROLLBACK] Hatalı skor engellendi ({err}); eski başlık korundu: '{v2.title}'")

    token = CancellationToken()
    token.cancel()
    try:
        await soc.register_vulnerability(
            102, VulnerabilityType.SOFTWARE, "İptal Edilecek Kayıt", 5.0, due(5),
            cancellation_token=token, software_name="Zip", software_version="1.0",
        )
    except asyncio.CancelledError as err:
        print(f"  [İPTAL] CancellationToken çalıştı: {err}")

    pause(interactive)
    await show_unified_dashboard(soc)

    banner("SUNUM SENARYOSU TAMAMLANDI", "Tüm modüller ortak akış içinde hatasız çalıştırıldı.")


# =============================================================================
# 6. CANLI ETKİLEŞİMLİ YÖNETİM MENÜSÜ
# =============================================================================
async def menu_assets(soc: SecurityOperationsCenter) -> None:
    while True:
        print("\n--- MODÜL 1: VARLIK YÖNETİMİ ---")
        print("  [1] Varlıkları Listele")
        print("  [2] Yeni Varlık Ekle")
        print("  [3] Varlık İzole Et")
        print("  [4] İzole Varlığı Aktifleştir")
        print("  [0] Geri")
        ch = input("Seçim: ").strip()
        try:
            if ch == "0":
                break
            elif ch == "1":
                for a in soc.asset_service.list_assets():
                    print_asset(a)
            elif ch == "2":
                print("Tür: 1=Server  2=Workstation  3=NetworkDevice")
                t = input("Tür (1/2/3): ").strip()
                aid = int(input("Varlık ID (pozitif tam sayı): ").strip())
                name = input("Ad: ").strip()
                ip = input("IP Adresi: ").strip()
                unit = input("Birim: ").strip()
                crit = input("Kritiklik (low/medium/high): ").strip().lower()
                if t == "1":
                    os_name = input("İşletim Sistemi: ").strip()
                    asset: AssetBase = ServerAsset(aid, name, ip, unit, crit, os_name)
                elif t == "2":
                    user = input("Kullanıcı Adı: ").strip()
                    asset = WorkstationAsset(aid, name, ip, unit, crit, user)
                elif t == "3":
                    ports = int(input("Port Sayısı: ").strip())
                    asset = NetworkDeviceAsset(aid, name, ip, unit, crit, ports)
                else:
                    print("  [HATA] Geçersiz tür.")
                    continue
                soc.asset_service.add_asset(asset)
                print("  [EKLENDİ]")
                print_asset(asset)
            elif ch == "3":
                aid = int(input("İzole edilecek Varlık ID: ").strip())
                asset = soc.asset_service.isolate_asset(aid)
                print(f"  [İZOLASYON] {asset.name} izole edildi. Güncel risk: {asset.calcute_risk_score()}")
            elif ch == "4":
                aid = int(input("Aktifleştirilecek Varlık ID: ").strip())
                asset = soc.asset_service.restore_asset(aid)
                print(f"  [AKTİF] {asset.name} tekrar aktif. Güncel risk: {asset.calcute_risk_score()}")
        except (ValueError, TypeError, KeyError) as err:
            print(f"  [HATA] {err}")


async def menu_vulnerabilities(soc: SecurityOperationsCenter) -> None:
    while True:
        print("\n--- MODÜL 2: ZAFİYET YÖNETİMİ ---")
        print("  [1] Tüm Zafiyetleri Listele")
        print("  [2] Varlığa Yeni Zafiyet Ekle (Varlık Doğrulamalı)")
        print("  [3] Zafiyet Durumu Güncelle")
        print("  [0] Geri")
        ch = input("Seçim: ").strip()
        try:
            if ch == "0":
                break
            elif ch == "1":
                items = await soc.vuln_service.get_all_vulnerabilities_async()
                if not items:
                    print("  Kayıt yok.")
                for v in items:
                    print_vuln(v)
            elif ch == "2":
                aid = int(input("Kayıtlı Varlık ID: ").strip())
                print("Tür: 1=Yazılım  2=Yapılandırma  3=Zayıf Parola")
                t = input("Tür (1/2/3): ").strip()
                title = input("Başlık: ").strip()
                score = float(input("Önem Puanı (0-10): ").strip())
                d_date = input("Son Tarih (YYYY-AA-GG, boş=7 gün): ").strip() or due(7)
                if t == "1":
                    sw = input("Yazılım Adı: ").strip()
                    ver = input("Sürüm: ").strip()
                    v = await soc.register_vulnerability(aid, VulnerabilityType.SOFTWARE, title, score, d_date, software_name=sw, software_version=ver)
                elif t == "2":
                    cfg = input("Config Yolu: ").strip()
                    v = await soc.register_vulnerability(aid, VulnerabilityType.CONFIGURATION, title, score, d_date, config_path=cfg)
                elif t == "3":
                    acc = input("Hesap Adı: ").strip()
                    priv = input("Yetkili hesap mı? (e/h): ").strip().lower() == "e"
                    v = await soc.register_vulnerability(aid, VulnerabilityType.WEAK_PASSWORD, title, score, d_date, account_name=acc, is_privilaged=priv)
                else:
                    print("  [HATA] Geçersiz tür.")
                    continue
                print("  [EKLENDİ]")
                print_vuln(v)
            elif ch == "3":
                items = await soc.vuln_service.get_all_vulnerabilities_async()
                if not items:
                    print("  Güncellenecek zafiyet yok.")
                    continue
                for idx, v in enumerate(items, 1):
                    print(f"  {idx}) {v.title} (Varlık #{v.asset_id}) - {v.status.label}")
                sel = int(input("Sıra no: ").strip()) - 1
                print("Durum: 1=OPEN  2=IN_FIX  3=FIXED  4=ACCEPTED")
                smap = {
                    "1": VulnerabilityStatus.OPEN,
                    "2": VulnerabilityStatus.IN_FIX,
                    "3": VulnerabilityStatus.FIXED,
                    "4": VulnerabilityStatus.ACCEPTED,
                }
                updated = await soc.vuln_service.update_status_async(items[sel].vuln_id, smap[input("Seçim: ").strip()])
                print(f"  [GÜNCELLENDİ] {updated.title} -> {updated.status.label}")
        except (VulnerabilityException, ValueError, IndexError, KeyError) as err:
            print(f"  [HATA] {err}")


async def menu_incidents(soc: SecurityOperationsCenter) -> None:
    while True:
        print("\n--- MODÜL 3: OLAY YÖNETİMİ ---")
        print("  [1] Olayları Listele")
        print("  [2] Varlığa Yeni Olay Ekle (Birleşik Öncelik Hesaplı)")
        print("  [3] Olay Müdahalesi Başlat (İzolasyon + Zafiyet Çözümü)")
        print("  [4] Olayı Kapat")
        print("  [0] Geri")
        ch = input("Seçim: ").strip()
        try:
            if ch == "0":
                break
            elif ch == "1":
                incidents = soc.incident_repo.get_all_incidents()
                if not incidents:
                    print("  Olay yok.")
                for inc in incidents:
                    print_incident(inc)
            elif ch == "2":
                iid = int(input("Olay ID: ").strip())
                aid = int(input("Kayıtlı Varlık ID: ").strip())
                desc = input("Açıklama: ").strip()
                print("Tür: 1=Malware  2=Phishing  3=UnauthorizedAccess")
                t = input("Tür (1/2/3): ").strip()
                if t == "1":
                    fhash = input("Dosya Hash: ").strip()
                    mname = input("Zararlı Adı: ").strip()
                    lvl = input("Tehdit (low/medium/high/critical): ").strip().lower()
                    inc: IncidentBase = MalwareIncident(iid, aid, desc, fhash, mname, ThreatLevelStatus(lvl))
                elif t == "2":
                    sender = input("Gönderen E-posta: ").strip()
                    subj = input("Konu: ").strip()
                    link = input("Şüpheli Link (http/https): ").strip()
                    has_link = input("Link zararlı mı? (e/h): ").strip().lower() == "e"
                    inc = PhishingIncident(iid, aid, desc, sender, subj, link, has_link)
                elif t == "3":
                    uname = input("Kullanıcı Adı: ").strip()
                    ip = input("Kaynak IPv4: ").strip()
                    cnt = int(input("Deneme Sayısı: ").strip())
                    auth = input("Yetkili mi? (e/h): ").strip().lower() == "e"
                    inc = UnauthorizedAccessIncident(iid, aid, desc, uname, ip, cnt, auth, datetime.now())
                else:
                    print("  [HATA] Geçersiz tür.")
                    continue
                res = await soc.report_incident(inc)
                print(f"  [EKLENDİ] Modül 3 Öncelik: {res['base_priority']} -> Birleşik Öncelik: {res['combined_priority']}")
            elif ch == "3":
                iid = int(input("Müdahale edilecek Olay ID: ").strip())
                res = await soc.respond_and_contain(iid, isolate_if_critical=True, fix_related_vulns=True)
                print(
                    f"  [MÜDAHALE] Durum: {res['incident'].status} | "
                    f"Varlık İzolasyonu: {res['asset'].status} | "
                    f"Kapatılan Zafiyet: {len(res['fixed_vulns'])}"
                )
            elif ch == "4":
                iid = int(input("Kapatılacak Olay ID: ").strip())
                inc = soc.close_incident(iid)
                print(f"  [KAPATILDI] Olay #{inc.incident_id} -> {inc.status}")
        except (IncidentNotFoundError, IncidentAlreadyClosedError, InvalidIncidentError, ValueError, KeyError) as err:
            print(f"  [HATA] {err}")


async def interactive_menu() -> None:
    soc = SecurityOperationsCenter()
    await seed_demo_data(soc)

    while True:
        banner(
            "SİBER GÜVENLİK OLAY YÖNETİM SİSTEMİ - ANA MENÜ",
            "Modül 1 (Varlık) + Modül 2 (Zafiyet) + Modül 3 (Olay) Ortak Arayüzü",
        )
        print("  [1] Tam Sunum Senaryosunu Başlat (Adım Adım - Sıfırdan)")
        print("  [2] Varlık Yönetimi (Modül 1)")
        print("  [3] Zafiyet Yönetimi (Modül 2)")
        print("  [4] Olay Yönetimi ve Müdahale (Modül 3 + Ortak Akış)")
        print("  [5] Ortak Güvenlik Panosu (3 Modül Birleşik Rapor)")
        print("  [0] Çıkış")

        choice = input("\nSeçiminiz: ").strip()
        if choice == "0":
            print("\nÇıkış yapıldı.")
            break
        elif choice == "1":
            await run_integrated_presentation(interactive=True)
        elif choice == "2":
            await menu_assets(soc)
        elif choice == "3":
            await menu_vulnerabilities(soc)
        elif choice == "4":
            await menu_incidents(soc)
        elif choice == "5":
            await show_unified_dashboard(soc)
            pause(True)
        else:
            print("\nLütfen 0 ile 5 arasında bir seçim yapın.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Siber Güvenlik Olay Yönetim Sistemi - Ortak Main")
    parser.add_argument("--auto", action="store_true", help="3 modülün ortak sunum senaryosunu duraksamasız çalıştırır.")
    args = parser.parse_args()

    if args.auto:
        asyncio.run(run_integrated_presentation(interactive=False))
    else:
        asyncio.run(interactive_menu())
