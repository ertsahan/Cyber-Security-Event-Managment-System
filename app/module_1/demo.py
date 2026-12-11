import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.module_1.repositories.asset_repository import AssetRepository
from app.module_1.services.asset_service import AssetService

from app.module_1.implementations.server_asset import ServerAsset
from app.module_1.implementations.workstation_asset import WorkstationAsset
from app.module_1.implementations.network_device_asset import NetworkDeviceAsset

repository=AssetRepository()
service=AssetService(repository)

server=ServerAsset(
    asset_id=1,
    name="Ana sunucu",
    ip_address="192.168.1.10",
    owner_unit="IT",
    criticality="high",
    operating_system="linux"
)

service.add_asset(server)

workstation=WorkstationAsset(
    asset_id=2,
    name="Muhasebe Bilgisayarı",
    ip_address="192.168.1.11",
    owner_unit="muhasebe",
    criticality="medium",
    username="muhasebe01"
)
service.add_asset(workstation)
network_device=NetworkDeviceAsset(
    asset_id=3,
    name="Ana router",
    ip_address="192.168.1.12",
    owner_unit="IT",
    criticality="high",
    port_count=24
)
service.add_asset(network_device)

print("sistemdeki varlıklar:")
for asset in service.list_assets():
    print(
        f"ID: {asset.asset_id} | "
        f"Ad: {asset.name} | "
        f"Tür: {asset.get_asset_type()} | "
        f"Kritiklik: {asset.criticality}"
    )

print("\nVarlık risk puanları:")
for asset in service.list_assets():
    risk=service.calcute_asset_risk(asset.asset_id)
    print(f"{asset.name}: {risk}")

print("\nSunucu izolasyon işlemi:")
service.isolate_asset(1)
server=service.get_asset(1)
print(f"{server.name} durumu: {server.status}")
print(f"Güncel risk puanı: {service.calcute_asset_risk(1)}")

print("\nIT birimindeki izole varlık sayısı:")
count=service.count_isolated_assets_by_unit("IT")
print(count)

print("\nSunucu tekrar aktifleşitiriliyor:")
service.restore_asset(1)
server=service.get_asset(1)
print(f"{server.name} durumu: {server.status}")
print(f"Güncel risk puanı: {service.calcute_asset_risk(1)}")

print("\nIT birimine ait varlıklar:")
it_assets=service.list_assets_by_unit("IT")
for asset in it_assets:
    print(f"{asset.name} - {asset.get_asset_type()}")

print("\nKritik varlıklar:")
critical_assets=service.list_critical_assets()
for asset in critical_assets:
    print(f"{asset.name} - Risk: {asset.calcute_risk_score()}")

print("\nIT birimindeki izole varlık sayısı:")
count=service.count_isolated_assets_by_unit("IT")
print(count)

print("\nVarlık güncelleme:")
server.name="Güncellenmiş ana sunucu"
service.update_asset(server)
print(f"Yeni varlık adı: {service.get_asset(1).name}")
