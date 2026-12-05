from ..abstract.AbstractUnitOfWork import AbstractUnitOfWork
from ...base.abstract.AbstractVulnerabilityRepositoryBase import AbstractVulnerabilityRepositoryBase
from ...base.concretes.VulnerabilityBase import VulnerabilityBase
from typing import final,List
from copy import deepcopy

@final
class UnitOfWork(AbstractUnitOfWork):
    def __init__(
            self,
            repository:AbstractVulnerabilityRepositoryBase
    ) -> None:
        self._repository = repository
        self._snapshot: List[VulnerabilityBase] = []

    @property
    def vulnerabilities(self) -> AbstractVulnerabilityRepositoryBase:
        return self._repository

    async def save_changes_async(self, cancellation_token = None):
        if cancellation_token:
            cancellation_token.raise_if_cancelled()

        items = await self._repository.get_all_async()
        new_list = []

        for item in items:
            new_list.append(deepcopy(item))

        self._snapshot = new_list

    async def rollback_async(self) -> None:
        items = await self._repository.get_all_async()

        # İşin bütün olayı burada, bir hata varsa hatayı listeden silecez, ve elimizdeki en son olan
        #  sağlam yedeğe geri göndereceğiz. Bütün mevzu bu :)
        for item in items:
            await self._repository.remove_async(deepcopy(item.vuln_id))

        for saved_item in self._snapshot:
            await self._repository.add_async(deepcopy(saved_item)) # Çok ii değil mi ya :D
    