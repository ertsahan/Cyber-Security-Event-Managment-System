from app.module_1.base.asset_base import AssetBase



"""varlık kayıtlarını yöneten repository sınıfı"""
class AssetRepository:
    def __init__(self):
        self._assets={}

    def add(self,asset):
        #yeni varlık kaydeder
        if not isinstance(asset,AssetBase):
            raise TypeError("eklenecek nesne bir AssetBase olamlıdır")
        if asset.asset_id in self._assets:
            raise ValueError("bu ID zaten kayıtlı")

        self._assets[asset.asset_id]=asset
        return asset

    def remove(self,asset_id):
        #id üzerinden varlık siler
        if asset_id not in self._assets:
            raise KeyError("varlık bulunamadı")

        return self._assets.pop(asset_id)

    def get_by_id(self,asset_id):
        #id üzerinden varlık bulur
        return self._assets.get(asset_id)

    def update(self,asset):
        #mevcut varlğı günceller
        if asset.asset_id not in self._assets:
            raise KeyError("güncellenecek varlık bulunamadı")

        self._assets[asset.asset_id] = asset
        return asset
    
    def get_all(self):
        #tüm varlıkları listeler
        return list(self._assets.values())

    def filter_by_criticality(self,criticality):
        #kritiklik seviyesine göre filtreler
        if criticality not in ("low","medium","high"):
            raise ValueError("geçersiz kritiklik seviyesi")
        
        return[
            asset for asset in self._assets.values()
            if asset.criticality ==criticality
        ]

    def filter_by_status(self,status):
        #durum bilgisine göre varlıkları filtreler
        if status not in ("active","isolated","retired"):
            raise ValueError("geçersiz varlık durumu")

        return [
            asset for asset in self._assets.values()
            if asset.status == status
        ]

    def count(self):
        #kayıtlı toplam varlık sayısını döndürür
        return len(self._assets)

    def exists(self,asset_id):
        #id ile varlık kaydının bulunup bulunmadığını kontrol eder
        return asset_id in self._assets

    def clear(self):
        #bütün kayıtları temizler
        self._assets.clear()

    