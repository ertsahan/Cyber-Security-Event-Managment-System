import unittest
from app.module_1.implementations.server_asset import ServerAsset
from app.module_1.repositories.asset_repository import AssetRepository
from app.module_1.services.asset_service import AssetService
from app.module_1.implementations.workstation_asset import WorkstationAsset
from app.module_1.implementations.network_device_asset import NetworkDeviceAsset
from app.module_1.base.asset_base import AssetBase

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

    def test_list_critical_assets(self):
        #yüksek kritiklik seviyesindeki varlıkları listeleme testi,list_critical_assets metodu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server1=ServerAsset(
            asset_id=50,
            name="kritik sunucu",
            ip_address="192.168.1.50",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=51,
            name="normal sunucu",
            ip_address="192.168.1.51",
            owner_unit="IT",
            criticality="low",
            operating_system="windows"
        )

        service.add_asset(server1)
        service.add_asset(server2)

        sonuc=service.list_critical_assets()

        self.assertEqual(len(sonuc),1)
        self.assertEqual(sonuc[0].asset_id,50)

    def test_list_assets_by_unit(self):
        #belirli birime ait varlıkları listeleme testi , list_assets_by_unit metodu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server1=ServerAsset(
            asset_id=60,
            name="IT sunucusu",
            ip_address="192.168.1.60",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=61,
            name="muhasebe sunucusu",
            ip_address="192.168.1.61",
            owner_unit="muhasebe",
            criticality="medium",
            operating_system="windows"
        )

        service.add_asset(server1)
        service.add_asset(server2)

        sonuc=service.list_assets_by_unit("IT")

        self.assertEqual(len(sonuc),1)
        self.assertEqual(sonuc[0].asset_id,60)

    def test_count_isolated_assets_by_unit(self):
        #count_isolated_assets_by_unit metodu testi, bir birime ait izole edilmiş varlıkların sayısını hesapşar
        repository=AssetRepository()
        service=AssetService(repository)

        server1=ServerAsset(
            asset_id=70,
            name="sunucu 1",
            ip_address="192.168.1.70",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=71,
            name="sunucu 2",
            ip_address="192.168.1.71",
            owner_unit="IT",
            criticality="medium",
            operating_system="windows"
        )

        server3=ServerAsset(
            asset_id=72,
            name="sunucu 3",
            ip_address="192.168.1.72",
            owner_unit="muhasebe",
            criticality="low",
            operating_system="linux"
        )
        service.add_asset(server1)
        service.add_asset(server2)
        service.add_asset(server3)

        service.isolate_asset(70)
        service.isolate_asset(71)
        service.isolate_asset(72)

        sonuc=service.count_isolated_assets_by_unit("IT")

        self.assertEqual(sonuc,2)

    def test_calcute_asset_risk(self):
        #calcute_asset_risk metodu testi , varlığın risk puanını hesaplar
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=80,
            name="risk testi sunucusu",
            ip_address="192.168.1.80",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        service.add_asset(server)

        sonuc=service.calcute_asset_risk(80)
        self.assertEqual(sonuc,90)

    def test_calcute_isolate_asset_risk(self):
        #izole edilmiş bir varlığın risk puanı hesaplaması ,calcute_asset_risk metodu
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=81,
            name="izole sunucu",
            ip_address="192.168.1.81",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        service.add_asset(server)
        service.isolate_asset(81)

        sonuc=service.calcute_asset_risk(81)
        self.assertEqual(sonuc,70)

    def test_calcute_retired_asset_risk(self):
        #kullanımdan kaldırılmış bir varlığın risk hesaplaması ,calcute_asset_risk metodu
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=82,
            name="kullanımdan kaldırılmış sunucu",
            ip_address="192.168.1.82",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        service.add_asset(server)
        server.update_status("retired")

        sonuc=service.calcute_asset_risk(82)

        self.assertEqual(sonuc,0)
        
    def test_restore_active_asset(self):
        #active olan bir varlığı tekrar active yapma hatası testi, restore_asset metodu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=83,
            name="aktif snucu",
            ip_address="192.168.1.83",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        ) 
        service.add_asset(server)
        with self.assertRaises(ValueError):
            service.restore_asset(83)

    def test_restore_isolated_asset(self):
        #izole edilmiş bir varlığı active yapma tesit ,restore_asset metodu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=84,
            name="izole sunucu",
            ip_address="192.168.1.84",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        service.add_asset(server)
        service.isolate_asset(84)

        sonuc=service.restore_asset(84)
        self.assertEqual(sonuc.status,"active")

    def test_remove_asset(self):
        #remove_asset metodu testi ,varlık silme testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=85,
            name="silinecek sunucu",
            ip_address="192.168.1.85",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        ) 
        service.add_asset(server)

        sonuc=service.remove_asset(85)

        self.assertEqual(sonuc.asset_id,85)
        with self.assertRaises(ValueError):
            service.get_asset(85)

    def test_remove_asset_olmayan_varlık(self):
        #olmayan bir varlık silerken silinmeye çalışıldığında hata oluşuyo mu testi
        repository=AssetRepository()
        service=AssetService(repository)

        with self.assertRaises(KeyError):
            service.remove_asset(999)

    def test_update_asset_olmayan_varlık(self):
        #olmayan varlığı güncellemeye çalışma testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=999,name="olmayan sunucu",
            ip_address="192.168.1.99",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        with self.assertRaises(ValueError):
            service.update_asset(server)

    def test_restore_asset_retired(self):
        #retired olan bir varlığı geri yükleme
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=100,
            name="eski sunucu",
            ip_address="192.168.1.100",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        service.add_asset(server)
        server.update_status("retired")
        with self.assertRaises(ValueError):
            service.restore_asset(100)

    def test_isolate_asset_izole_olan_varlık(self):
        #zaten izole olan bir varlığı izole yapmaya çalışmak
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=101,
            name="test sunucusu",
            ip_address="192.168.1.101",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        service.add_asset(server)
        service.isolate_asset(101)

        sonuc=service.isolate_asset(101)
        self.assertEqual(sonuc.status,"isolated")

    def test_isolate_asset_retired_varlık(self):
        #retired bir varlığı izole etme testi
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=102,
            name="retired sunucu",
            ip_address="192.168.1.102",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )    
        service.add_asset(server)
        server.update_status("retired")
        with self.assertRaises(ValueError):
            service.isolate_asset(102)

    def test_list_assets_fazla_varlık(self):
        #list_assets metodu birden fazla varlığı doğru şekilde döndürüyo mu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server1=ServerAsset(
            asset_id=103,
            name="sunucu 1",
            ip_address="192.168.1.103",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=104,
            name="sunucu 2",
            ip_address="192.168.1.104",
            owner_unit="IT",
            criticality="medium",
            operating_system="windows"
        )
        service.add_asset(server1)
        service.add_asset(server2)

        sonuc=service.list_assets()

        self.assertEqual(len(sonuc),2)
        self.assertEqual(sonuc[0].asset_id,103)
        self.assertEqual(sonuc[1].asset_id,104)
        self.assertEqual(sonuc[1].operating_system,"windows")
        self.assertEqual(sonuc[0].operating_system,"linux")
        
    def test_list_assets_boş(self):
        #list_assets boş liste döndürüyo mu testi
        repository=AssetRepository()
        service=AssetService(repository)

        sonuc=service.list_assets()
        self.assertEqual(sonuc,[])
        self.assertEqual(len(sonuc),0)

    def test_list_assets_by_unit_boş(self):
        #birime göre boş liste 
        repository=AssetRepository()
        service=AssetService(repository)

        server=ServerAsset(
            asset_id=105,
            name="test sunucusu",
            ip_address="192.168.1.105",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )  
        service.add_asset(server)

        sonuc=service.list_assets_by_unit("muhasebe")

        self.assertEqual(sonuc,[])
        self.assertEqual(len(sonuc),0)

    def test_list_critical_assets_fazla_varlık(self):
        #list_critical_assets metodu birden fazla varlıkla doğru sonucu veriyo mu testi
        repository=AssetRepository()
        service=AssetService(repository)

        server1=ServerAsset(
            asset_id=106,
            name="kritik sunucu",
            ip_address="192.168.1.106",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )

        server2=ServerAsset(
            asset_id=107,
            name="normal sunucu",
            ip_address="192.168.1.107",
            owner_unit="IT",
            criticality="medium",
            operating_system="linux"
        )
        service.add_asset(server1)
        service.add_asset(server2)
        sonuc=service.list_critical_assets()

        self.assertEqual(len(sonuc),1)
        self.assertEqual(sonuc[0].asset_id,106)
        self.assertEqual(sonuc[0].criticality,"high")
        self.assertEqual(sonuc[0].ip_address,"192.168.1.106")

    def test_get_asset_type(self):
        #get_asset_type methodu testi ,varlığın türü testi
        server=ServerAsset(
            asset_id=201,
            name="test sunucus",
            ip_address="192.168.1.201",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        self.assertEqual(server.get_asset_type(),"server")

    def test_get_asset_type_fazla(self):
        #get_asset_type metodu testi, bütün sınıflarda     
        server=ServerAsset(
            asset_id=301,
            name="sunucu",
            ip_address="192.168.1.1",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        workstation=WorkstationAsset(
            asset_id=302,
            name="bilgisayar",
            ip_address="192.168.1.2",
            owner_unit="IT",
            criticality="medium",
            username="akif"   
        )
        network=NetworkDeviceAsset(
            asset_id=303,
            name="switch",
            ip_address="192.168.1.3",
            owner_unit="IT",
            criticality="low",
            port_count=24 
        )
        self.assertEqual(server.get_asset_type(),"server")
        self.assertEqual(workstation.get_asset_type(),"workstation")
        self.assertEqual(network.get_asset_type(),"network")

    def test_from_dict(self):
        #from_dict methodu testi
        data={
            "asset_id":401,
            "name":"ana sunucu",
            "ip_address":"192.168.1.10",
            "owner_unit":"IT",
            "criticality":"high",
            "operating_system":"linux"
        }

        server=ServerAsset.from_dict(data)

        self.assertEqual(server.asset_id,401)
        self.assertEqual(server.name,"ana sunucu")
        self.assertEqual(server.ip_address,"192.168.1.10")
        self.assertEqual(server.owner_unit,"IT")
        self.assertEqual(server.criticality,"high")
        self.assertEqual(server.operating_system,"linux")
        self.assertEqual(server.get_asset_type(),"server")

    def test_from_dict_list(self):
        #from_dict_list methodu testi , sözlük listesinden nesne oluşturma testi
        data_list=[
            {
                "asset_id": 402,
            "name": "Sunucu 1",
            "ip_address": "192.168.1.20",
            "owner_unit": "IT",
            "criticality": "high",
            "operating_system": "linux"
            },
            {
                "asset_id": 403,
            "name": "Sunucu 2",
            "ip_address": "192.168.1.21",
            "owner_unit": "IT",
            "criticality": "medium",
            "operating_system": "windows"
            }
        ]
        servers=ServerAsset.from_dict_list(data_list)

        self.assertEqual(len(servers), 2)
        self.assertEqual(servers[0].asset_id, 402)
        self.assertEqual(servers[1].asset_id, 403)
        self.assertEqual(servers[0].get_asset_type(), "server")

    def test_from_dict_list_hatali(self):
        #hatalı bir liste girilirse nolur kontrolü
        with self.assertRaises(TypeError):
            ServerAsset.from_dict_list("geçersiz veri")

    def test_validate_criticality(self):
        #validate_criticality methodu testi
        self.assertTrue(AssetBase.validate_criticality("low"))
        self.assertTrue(AssetBase.validate_criticality("medium"))
        self.assertTrue(AssetBase.validate_criticality("high"))

        with self.assertRaises(ValueError):
            AssetBase.validate_criticality("çok yüksek")

    def test_criticality_setter(self):
        #criticality.setter ı kontrol eden test
        server=ServerAsset(
            asset_id=501,
            name="test sunucusu",
            ip_address="192.168.1.50",
            owner_unit="IT",
            criticality="low",
            operating_system="linux"
        )

        server.criticality="high"
        self.assertEqual(server.criticality,"high")
        with self.assertRaises(ValueError):
            server.criticality="invalid"

    def test_status_setter(self):
        #status.setter ı kontrol eden test
        server=ServerAsset(
            asset_id=502,
            name="Test Sunucusu",
            ip_address="192.168.1.52",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        server.status="isolated"
        self.assertEqual(server.status,"isolated")
        with self.assertRaises(ValueError):
            server.status="bozuk"

    def test_ip_address_setter(self):
        #ip_address.setter ı kontrol eden test
        server = ServerAsset(
            asset_id=503,
            name="Test Sunucusu",
            ip_address="192.168.1.53",
            owner_unit="IT",
            criticality="high",
            operating_system="linux"
        )
        server.ip_address="192.168.1.100"

        self.assertEqual(server.ip_address,"192.168.1.100")
        with self.assertRaises(ValueError):
            server.ip_address="gecersiz_ip"

    def test_name_setter(self):
        #name.setter ı kontrol eden test
        asset = ServerAsset(
            asset_id=1,
            name="Eski Sunucu",
            ip_address="192.168.1.10",
            owner_unit="IT",
            criticality="high",
            operating_system="Linux"
        )
        asset.name="yeni sunucu"
        self.assertEqual(asset.name,"yeni sunucu")
        with self.assertRaises(ValueError):
            asset.name="    "

    def test_owner_unit_setter(self):
        #owner_unit.setter ı kontrol eden test
        asset = ServerAsset(
            asset_id=1,
            name="Sunucu",
            ip_address="192.168.1.10",
            owner_unit="IT",
            criticality="high",
            operating_system="Linux"
        )
        asset.owner_unit="yazılım"
        self.assertEqual(asset.owner_unit,"yazılım")
        with self.assertRaises(ValueError):
            asset.owner_unit="   "

    def test_yanlis_asset_id(self):
        #asset_id nin doğru olup olmadığını kontrol eder
        invalid_ids=[-5,"abc",2.5,True,0]

        for id in invalid_ids:
            with self.subTest(asset_id=id):
                with self.assertRaises(ValueError):
                    ServerAsset(
                        asset_id=id,
                        name="Sunucu",
                        ip_address="192.168.1.10",
                        owner_unit="IT",
                        criticality="high",
                        operating_system="Linux"
                    )

    def test_risk_polymorphism(self):
        #calcute_risk_score methodu için polymorphism testi
        assets = [
            ServerAsset(
                asset_id=1,
                name="Sunucu",
                ip_address="192.168.1.10",
                owner_unit="IT",
                criticality="high",
                operating_system="Linux"
            ),
            WorkstationAsset(
                asset_id=2,
                name="Bilgisayar",
                ip_address="192.168.1.11",
                owner_unit="IT",
                criticality="high",
                username="Akif"
            ),
            NetworkDeviceAsset(
                asset_id=3,
                name="Router",
                ip_address="192.168.1.12",
                owner_unit="IT",
                criticality="high",
                port_count=24
            )
        ]   
        risk_scores=[]
        for asset in assets:
            risk_scores.append(asset.calcute_risk_score())

        self.assertEqual(risk_scores, [90,80,100])

    def test_yanlis_add(self):
        #AssetBase olmayan bir nesne ekleme testi
        repository=AssetRepository()
        with self.assertRaises(TypeError):
            repository.add("sunucu")

    def test_list_assets_by_invalid_unit(self):
        repository = AssetRepository()
        service = AssetService(repository)

        with self.assertRaises(ValueError):
            service.list_assets_by_unit("")

        with self.assertRaises(ValueError):
            service.list_assets_by_unit(None)
    
    def test_count_isolated_assets_by_invalid_unit(self):
        repository = AssetRepository()
        service = AssetService(repository)

        with self.assertRaises(ValueError):
            service.count_isolated_assets_by_unit("")

        with self.assertRaises(ValueError):
            service.count_isolated_assets_by_unit(None)
        
if __name__ =="__main__":
    unittest.main()


    