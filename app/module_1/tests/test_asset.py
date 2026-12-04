import unittest
from app.module_1.implementations.server_asset import ServerAsset
from app.module_1.repositories.asset_repository import AssetRepository
from app.module_1.services.asset_service import AssetService

class TestAsset(unittest.TestCase):
    def test_creation(self):
        #sunucu oluşturabiliyor mu testi
        server=ServerAsset(
            asset_id=1,
            name="Web Server",
            ip_address="192.168.1.10",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        self.assertEqual(server.asset_id,1)#asset_id 1 e eşit mi
        self.assertEqual(server.name,"Web Server")
        self.assertEqual(server.ip_address,"192.168.1.10")
        self.assertEqual(server.criticality,"high")
        self.assertEqual(server.status,"active")

    def test_ip(self):
        #ip adresi geçerli mi testi
        with self.assertRaises(ValueError):
            ServerAsset(
                asset_id=2,
                name="Test Server",
                ip_address="999.999.999.999",
                owner_unit="IT",
                criticality="high",
                operating_system="linux"
            )

    def test_isolated(self):
        #varlığı izole etme testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=3,
            name="database server",
            ip_address="192.168.1.20",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        service.add_asset(server)
        service.isolate_asset(3)

        self.assertEqual(server.status,"isolated")

    def test_repository(self):
        #repository testi , aynı id 2 kez eklemeye çalışmak
        repository =AssetRepository()

        server1=ServerAsset(
            asset_id=1,
            name="server1",
            ip_address="192.168.1.10",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=1,
            name="server2",
            ip_address="192.168.1.20",
            owner_unit="IT",
            criticality="medium",
            operating_system="windows"
        )

        repository.add(server1)
        with self.assertRaises(ValueError):
            repository.add(server2)

    def test_actived(self):
        #izole edilmiş sunucuyu aktif hale getirme testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=5,
            name="database server",
            ip_address="192.168.1.50",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        service.add_asset(server)
        service.isolate_asset(5)
        service.restore_asset(5)

        self.assertEqual(server.status,"active")

    def test_remove(self):
        #kayıtlı bir varlığı kaldırma
        repository=AssetRepository()

        server=ServerAsset(
            asset_id=6,
            name="test server",
            ip_address="192.168.1.60",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        repository.add(server)
        removed_asset=repository.remove(6)
        self.assertEqual(removed_asset.asset_id,6)
        self.assertFalse(repository.exists(6))

    def test_remove_olmayan_varlık(self):
        #olmayan varlığı kaldırma
        repository=AssetRepository()

        with self.assertRaises(KeyError):
            repository.remove(999)

    def test_get_by_id(self):
        #id ile varlık bulma
        repository=AssetRepository()

        server =ServerAsset(
            asset_id=8,
            name="test server",
            ip_address="192.168.1.80",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        repository.add(server)
        found_asset =repository.get_by_id(8)
        self.assertEqual(found_asset,server)
        self.assertEqual(found_asset.asset_id,8)

    def test_kritiklik_seviyesi_kontrolü(self):
        #kritiklik seviyesi arama kontrolü filter_by_criticality metodunun testi
        repository= AssetRepository()

        server1=ServerAsset(
            asset_id=10,
            name="server1",
            ip_address="192.168.1.10",
            owner_unit="IT",
            criticality="low",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=11,
            name="server2",
            ip_address="192.168.1.11",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server3=ServerAsset(
            asset_id=12,
            name="server3",
            ip_address="192.168.1.12",
            owner_unit="IT",
            criticality="medium",
            operating_system="windows"
        )

        repository.add(server1)
        repository.add(server2)
        repository.add(server3)

        istenen=repository.filter_by_criticality("high")
        self.assertEqual(len(istenen),1)
        self.assertEqual(istenen[0].asset_id,11)

    def test_durum_bilgisi_kontrolü(self):
        #durum bilgisi kontrolü testi filter_by_status metodunun testi
        repository=AssetRepository()
        service=AssetService(repository)
        
        server1=ServerAsset(
            asset_id=21,
            name="server1",
            ip_address="192.168.1.21",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=22,
            name="server2",
            ip_address="192.168.1.22",
            owner_unit="IT",
            criticality="medium",
            operating_system="windows"
        )
        repository.add(server1)
        repository.add(server2)

        service.isolate_asset(21)

        istenen=repository.filter_by_status("isolated")

        self.assertEqual(len(istenen),1)
        self.assertEqual(istenen[0].asset_id,21)

    def test_update(self):
        #update metodunun testi
        repository=AssetRepository()

        server = ServerAsset(
            asset_id=30,
            name="eski sunucu",
            ip_address="192.168.1.30",
            owner_unit="IT",
            criticality="low",
            operating_system="linux"
        )

        repository.add(server)

        update_server=ServerAsset(
            asset_id=30,
            name="yeni sunucu",
            ip_address="192.168.1.31",
            owner_unit="IT",
            criticality="high",
            operating_system="windows"
        )

        repository.update(update_server)

        sonuc=repository.get_by_id(30)

        self.assertEqual(sonuc.name,"yeni sunucu")
        self.assertEqual(sonuc.criticality, "high")
        self.assertEqual(sonuc.operating_system,"windows")
        self.assertEqual(sonuc.ip_address,"192.168.1.31")

    def test_update_hatalı(self):
        #olmayan bir varlığı update etmeye çalışma testi
        repository=AssetRepository()

        server=ServerAsset(
            asset_id=99,
            name="test sunucusu",
            ip_address="192.168.1.99",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        with self.assertRaises(KeyError):
            repository.update(server)

    def test_update_asset(self):
        #update_asset metodu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=40,
            name="eski sunucu",
            ip_address="192.168.1.40",
            owner_unit="IT",
            criticality="low",
            operating_system="linux"
        )
        service.add_asset(server)
        update_server=ServerAsset(
            asset_id=40,
            name="yeni sunucu",
            ip_address="192.168.1.41",
            owner_unit="IT",
            criticality="high",
            operating_system="windows"
        )
        service.update_asset(update_server)
        sonuc=service.get_asset(40)
        self.assertEqual(sonuc.name,"yeni sunucu")
        self.assertEqual(sonuc.ip_address,"192.168.1.41")
        self.assertEqual(sonuc.criticality,"high")
        self.assertEqual(sonuc.operating_system,"windows")
        


    if __name__ =="main":
        unittest.main()


    