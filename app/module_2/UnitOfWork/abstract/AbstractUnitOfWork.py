from abc import ABC,abstractmethod
from ...base.abstract.AbstractVulnerabilityRepositoryBase import AbstractVulnerabilityRepositoryBase
from typing import Optional # Opsiyonel olarak girilmesi istenilen parametre değerini ifade eder 
import inspect
from ..CancellationToken import CancellationToken

class AbstractUnitOfWork(ABC):

    @property
    @abstractmethod
    def vulnerabilities(self) -> AbstractVulnerabilityRepositoryBase:
        member_name = inspect.currentframe().f_code.co_name
        raise NotImplementedError(f"{member_name} property'si override edilmek zorundadır!")

    @abstractmethod
    async def save_changes_async(self,cancellation_token:Optional[CancellationToken] = None) -> None:
        method_name = inspect.currentframe().f_code.co_name
        raise NotImplementedError(f"{method_name} property'si override edilmek zorundadır!")

    @abstractmethod
    async def rollback_async(self) -> None:
        method_name = inspect.currentframe().f_code.co_name
        raise NotImplementedError(f"{method_name} property'si override edilmek zorundadır!")
