from VulnerabilityException import VulnerabilityException
from typing import final

@final
class InvalidStatusTransitionException(VulnerabilityException):
    default_message = "Geçersiz zafiyet durumu veya izin verilmeyen durum geçişi."