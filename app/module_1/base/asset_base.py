from abc import ABC,abstractmethod
import ipaddress

"""temel sinif"""
class AssetBase(ABC):
    def __init__(self,asset_id,name,ip_address,owner_unit,criticality,status="active"):
        if not isinstance(asset_id,int) or isinstance(asset_id,bool) or asset_id<=0:
            raise ValueError("asset_id pozitif bir tam sayı olmalıdır")
        
        self._asset_id=asset_id
        self.name=name
        self.ip_address=self.validate_ip(ip_address)
        self.owner_unit=owner_unit
        self.criticality=criticality
        self.status=status

        self.validate_criticality(criticality)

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

    @name.setter
    def name(self,yeni):
        if not isinstance(yeni,str) or not yeni.strip():
            raise ValueError("varlık adı boş olamaz")
        self._name=yeni

    @property
    def ip_address(self):
        return self._ip_address

    @ip_address.setter
    def ip_address(self,yeni):
        self._ip_address=self.validate_ip(yeni)


    @property
    def owner_unit(self):
        return self._owner_unit

    @owner_unit.setter
    def owner_unit(self,yeni):
        if not isinstance(yeni,str) or not yeni.strip():
            raise ValueError("birim adı boş olamaz")
        self._owner_unit=yeni

    @property
    def criticality(self):
        return self._criticality

    @criticality.setter
    def criticality(self,yeni):
        self.validate_criticality(yeni)
        self._criticality=yeni


    @property
    def status(self):
        return self._status

    @status.setter
    def status(self,yeni):
        if yeni not in ("active","isolated","retired"):
            raise ValueError("geçersiz varlık durumu")
        self._status=yeni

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
    
    @classmethod
    def from_dict(cls,data):
        #sözlükteki bilgilerden varlık nesnesi oluiturur
        if not isinstance(data,dict):
            raise TypeError("veriler sözlük formatında olmalı")
        return cls(**data)

    @classmethod
    def from_dict_list(cls,data_list):
        #sözlük listesinden varlık nesneleri oluşturur
        if not isinstance(data_list,list):
            raise TypeError("veriler liste formatında olmalı")

        return [cls.from_dict(data) for data in data_list]

    @staticmethod
    def validate_criticality(criticality):
        #kritiklik seviyesini kontrol eder
        if criticality not in ("low","medium","high"):
            raise ValueError("geçersiz kritiklik seviyesi")
        return True
    