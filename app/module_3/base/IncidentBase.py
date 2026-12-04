from datetime import datetime
from abc import ABC , abstractmethod
import inspect

"""modülün ana classı"""
class IncidentBase(ABC) :
    def __init__(self,incident_id, asset_id, description, priority, opened_at, closed_at, status="new" ) :
        self.incident_id =incident_id
        self.asset_id =asset_id
        self.descriptpon = description
        self.priority =priority
        self.opened_at =opened_at
        self.closed_ad =closed_at
        self.status = status
        self.priority = None
        self.opened_at = datetime.now()
        self.closed_ad = None
        
    """soyut methodumuz"""
    @abstractmethod
    def calculate_pritority (self):
        method_name = inspect.currentframe().f_code.co_code
        raise NotImplementedError(f"{method_name} adlı method override edilmelidir!")