#varlık yönetimi işlemlerini gerçekleştiren servis
class AssetService:
    def __init__(self,repository):
        self._repository=repository

    def add_asset(self,asset):
        #yeni varlık ekler
        return self._repository.add(asset)

    def update_asset(self,asset):
        #varlık bilgilerini günceller
        self.get_asset(asset.asset_id)
        return self._repository.update(asset)

    def remove_asset(self,asset_id):
        #id üzerinden varlık siler
        return self._repository.remove(asset_id)

    def get_asset(self,asset_id):
        #id üzerinden varlık getirir
        asset=self._repository.get_by_id(asset_id)

        if asset is None:
            raise ValueError("varlık bulunamadı")

        return asset

    def list_assets(self):
        #bütün varlıkları listeler
        return self._repository.get_all()

    def list_critical_assets(self):
        #yüksek kritiklik seviyseindeki varlıkları listeler
        return self._repository.filter_by_criticality("high")

    def list_assets_by_unit(self,owner_unit):
        #belirli birime ait varlıkları listeler
        if not isinstance(owner_unit, str) or not owner_unit.strip():
            raise ValueError("geçersiz birim adı")

        return [
            asset for asset in self._repository.get_all()
            if asset.owner_unit==owner_unit
        ]

    def isolate_asset(self,asset_id):
        #varlığı ağdan izole eder
        asset=self.get_asset(asset_id)

        if asset.status=="retired":
            raise ValueError("kullanımdan kaldırılmış varlık izole edilemez")
        asset.update_status("isolated")
        return asset

    def restore_asset(self,asset_id):
        #izole edilmiş varlığı tekrar aktşf eder
        asset=self.get_asset(asset_id)

        if asset.status != "isolated":
            raise ValueError("Varlık zaten izole durumda değil.")

        asset.update_status("active")
        return asset

    def calcute_asset_risk(self,asset_id):
        #varlığın risk puanını hesaplar
        asset= self.get_asset(asset_id)
        return asset.calcute_risk_score()

    def count_isolated_assets_by_unit(self,owner_unit):
        #birime ait izole varlıkların sayısını hesaplar
        if not isinstance(owner_unit, str) or not owner_unit.strip():
            raise ValueError("geçersiz birim adı")
        return len([
            asset for asset in self._repository.get_all()
            if asset.owner_unit == owner_unit
            and asset.status == "isolated"
        ])

    