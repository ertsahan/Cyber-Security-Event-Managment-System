from typing import final,Dict,Type # Buradaki Type classı type() fonksiyonunun class halidir.
                                   # Dict de aynı şekildedir, ana amaç yazılan kodu tip güvenli bir şekilde yazmaktır.
from ..implementations.enums.ExceptionType import ExceptionType
from ..exceptions.VulnerabilityException import VulnerabilityException
from ..exceptions.VulnerabilityNotFoundException import VulnerabilityNotFoundException
from ..exceptions.UnknownVulnerabilityTypeException import UnknownVulnerabilityTypeException
from ..exceptions.InvalidVulnerabilityDataException import InvalidVulnerabilityDataException
from ..exceptions.InvalidStatusTransitionException import InvalidStatusTransitionException
from ..exceptions.InvalidSeverityScoreException import InvalidSeverityScoreException
from ..exceptions.UnknownExceptionTypeException import UnknownExceptionTypeException
from ..exceptions.InvalidAssetIdException import InvalidAssetIdException

@final
class ExceptionFactory:
    def __new__(cls):
        raise TypeError(f"{cls.__name__} sınıfından nesne oluşturulamaz!")

    @staticmethod
    def create(self,exceptipn_type:ExceptionType,*args,**kwargs) -> VulnerabilityException:
        mapping:Dict[ExceptionType,Type[VulnerabilityException]] = {
            ExceptionType.VULNERABILITY_NOT_FOUND: VulnerabilityNotFoundException,
            ExceptionType.UNKNOWN_VULNERABILITY_TYPE: UnknownVulnerabilityTypeException,
            ExceptionType.INVALID_VULNERABILITY_DATA: InvalidVulnerabilityDataException,
            ExceptionType.INVALID_STATUS_TRANSITION: InvalidStatusTransitionException,
            ExceptionType.INVALID_SEVERITY_SCORE: InvalidSeverityScoreException,
            ExceptionType.INVALID_ASSET_ID: InvalidAssetIdException
        }

        target_class:VulnerabilityException = mapping.get(exceptipn_type)
        if target_class is None or not issubclass(target_class,VulnerabilityException):
            raise UnknownExceptionTypeException(f"Bilinmeyen Hata Türü: {exceptipn_type}")

        return target_class(*args,**kwargs)
        