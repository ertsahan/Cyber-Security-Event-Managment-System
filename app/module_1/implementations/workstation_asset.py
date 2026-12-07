from app.module_1.base.asset_base import AssetBase

"""kullanıcı bilgisayarını temsil eder"""
class WorkstationAsset(AssetBase):
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality,username, status="active"):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality, status)
        self._username = username

    @property
    def username(self):
        return self._username

    def calcute_risk_score(self):
        """iş istasyonunun risk puanını hesaplıyor"""
        risk_scores={
            "low":20,
            "medium":50,
            "high":80
        }
        score = risk_scores[self.criticality]

        if self.status == "isolated":
            score -= 20
        elif self.status == "retired":
            score = 0

        return max(0,score)

    def get_asset_type(self):
        #iş istayonunun türünü döndürür
        return "workstation"
    

    