from typing import final,Dict
from enum import Enum
from ...exceptions.InvalidSeverityScoreException import InvalidSeverityScoreException
from ...exceptions.InvalidStatusTransitionException import InvalidStatusTransitionException
from ...exceptions.InvalidVulnerabilityDataException import InvalidVulnerabilityDataException
from ...exceptions.UnknownVulnerabilityTypeException import UnknownVulnerabilityTypeException
from ...exceptions.VulnerabilityNotFoundException import VulnerabilityNotFoundException

"""
Enum Yapısı Kitabi Tanımı;
Enum (Enumeration), bir değişkenin alabileceği sabit ve sınırlı sayıdaki değerleri anlamlı isimler altında gruplamaya yarayan veri yapısıdır.

Kodu okunaksız hale getiren 1, 2, 3 gibi sayılar veya yazım hatasına açık "aktif", "pasif" gibi metinler yerine, önceden tanımlı sabit etiketler kullanmamızı sağlar.
"""

@final
class ExceptionType(str,Enum):
    INVALID_SEVERITY_SCORE = "invalid_severity_score"
    INVALID_STATUS_TRANSITION = "invalid_status_transition"
    INVALID_VULNERABILITY_DATA = "invalid_vulnerability_data"
    UNKNOWN_VULNERABILITY_TYPE = "unknown_vulnerability_type"
    VULNERABILITY_NOT_FOUND = "vulnerability_not_found"
    INVALID_ASSET_ID = "invalid_asset_id"
