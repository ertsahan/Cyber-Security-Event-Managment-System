from app.module_1.base.asset_base import AssetBase

"""ağ cihazlarını temsil eder"""
class NetworkDeviceAsset(AssetBase):
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality,port_count, status="active"):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality, status)

        if not isinstance(port_count,int) or port_count<=0:
            raise ValueError("port sayısı pozitif bir tam sayı olmalı")
        self._port_count=port_count

    @property
    def port_count(self):
        return self._port_count

    def calcute_risk_score(self):
        """ağ cihazının risk puanını hesaplar"""
        risk_scores={
            "low":40,
            "medium":70,
            "high":100
        }
        score = risk_scores[self.criticality]
        if self.status == "isolated":
            score -=20
        elif self.status == "retired":
            score = 0 

        return max(0,score)

    def get_asset_type(self):
        #ağ cihazının türünü döndürür
        return "network"

    