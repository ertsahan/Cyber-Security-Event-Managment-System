from app.module_1.base.asset_base import AssetBase

"""sunucu varlığını temsil eder"""
class ServerAsset(AssetBase):
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality,operating_system, status="active"):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality, status)
        self._operating_system=operating_system

    @property
    def operating_system(self):
        return self._operating_system

    def calcute_risk_score(self):
        """sunucunun kritiklik seviyesine göre risk puanı hesaplıyor"""
        risk_scores={
            "low":30,
            "medium":60,
            "high":90
        }
        score = risk_scores[self.criticality]
        if self.status =="isolated":
            score -=20
        elif self.status =="retired":
            score = 0

        return max(0,score)

    def get_asset_type(self):
        #sunucunun türünü döndürür
        return "server"
