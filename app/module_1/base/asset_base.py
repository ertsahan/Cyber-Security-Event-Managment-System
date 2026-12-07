from abc import ABC,abstractmethod
import ipaddress

"""temel sinif"""
class AssetBase(ABC):
    def __init__(self,asset_id,name,ip_address,owner_unit,criticality,status="active"):
        self._asset_id=asset_id
        self._name=name
        self._ip_address=self.validate_ip(ip_address)
        self._owner_unit=owner_unit
        self._criticality=criticality
        self._status=status

        if criticality not in ("low","medium","high"):
            raise ValueError("geçersiz kritiklik seviyesi")

        if status not in ("active","isolated","retired"):
            raise ValueError("geçersiz varlık durumu")

    """"IP adresin geçerliliğini kontrol eder"""
    @staticmethod 
    def validate_ip(ip_address):
        try:
            return str(ipaddress.ip_address(ip_address))
        except ValueError:
            raise ValueError("geçersiz IP adresi")

    @property
    def asset_id(self):
        return self._asset_id

    @property
    def name(self):
        return self._name

    @property
    def ip_address(self):
        return self._ip_address

    @property
    def owner_unit(self):
        return self._owner_unit

    @property
    def criticality(self):
        return self._criticality

    @property
    def status(self):
        return self._status

    """varlığın durumunu günceller"""
    def update_status(self,new_status):
        if new_status not in ("active","isolated","retired"):
            raise ValueError("geçersiz durum")
        self._status=new_status

    @abstractmethod
    def calcute_risk_score(self):
        """alt sınıflar kendi risk hesaplama yöntemlerini girecek"""
        pass

    @abstractmethod
    def get_asset_type(self):
        #varlığın türünü döndürür
        pass
    