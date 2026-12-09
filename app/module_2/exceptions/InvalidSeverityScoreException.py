from VulnerabilityException import VulnerabilityException
from typing import final

@final
class InvalidSeverityScoreException(VulnerabilityException):
    default_message = "Önem puanı 0.0 ile 10.0 arasında olmalıdır."