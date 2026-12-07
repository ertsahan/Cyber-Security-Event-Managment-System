from datetime import datetime
from abc import ABC , abstractmethod
import inspect

"""modülün ana classı"""
class IncidentBase(ABC) :
    def __init__(self,incident_id, asset_id, description, status="new" ) :
        self.incident_id =incident_id
        self.asset_id =asset_id
        self.description = description 
        self._status = status
        self._priority = None
        self._opened_at = datetime.now()
        self._closed_at = None
        
    """soyut methodumuz"""
    @abstractmethod
    def calculate_priority (self):
        method_name = inspect.currentframe().f_code.co_code
        raise NotImplementedError(f"{method_name} adlı method override edilmelidir!")
    
    """soyut methodumuz"""
    @abstractmethod
    def get_details(self):
        pass

    @property
    def status (self):
        return self._status
    @status.setter
    def status(self,value):
        if value == "new" or value == "investigating" or value == "contained" or value == "closed":
            self._status = value
        else:
            raise ValueError("Yanlış value girdiniz!")


    @property
    def priority(self):
        return self._priority

    @priority.setter
    def priority(self, value):
        if value == "Düşük" or value == "Orta" or value == "Yüksek" or value == "Kritik" or value == None:
            self._priority = value
        else:
            raise ValueError("Yanlış öncelik değeri!")
        
    @property
    def opened_at (self):
        return self._opened_at    
    @property
    def closed_at (self):
        return self._closed_at
    """olaylerı(verileri) jsona kaydetmemize yarayacak fonksiyon"""
    def to_dict(self):
        veri = {
            "incident_id": self.incident_id,
            "asset_id": self.asset_id,
            "description": self.description,
            "status":self.status,
            "priority":self.priority,
            "opened_at":self.opened_at.isoformat(),
            "closed_at": self.closed_at.isoformat() if self.closed_at else None,
            "incident_type": type(self).__name__
            }
        return veri