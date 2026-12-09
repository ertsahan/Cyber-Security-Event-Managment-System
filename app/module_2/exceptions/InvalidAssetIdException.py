from typing import final
from .VulnerabilityException import VulnerabilityException

@final
class InvalidAssetIdException(VulnerabilityException):
    default_message = "Sistemde böyle bir product yok."
