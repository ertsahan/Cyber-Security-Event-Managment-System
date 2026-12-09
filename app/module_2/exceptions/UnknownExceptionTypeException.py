from typing import final
from .VulnerabilityException import VulnerabilityException

@final
class UnknownExceptionTypeException(VulnerabilityException):
    default_message = "Bilinmeyen hata türü."
