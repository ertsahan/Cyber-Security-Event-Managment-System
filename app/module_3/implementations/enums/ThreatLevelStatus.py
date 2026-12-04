from enum import Enum
from typing import final,Dict

@final
class ThreatLevelStatus(str,Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @property
    def labels(self) -> str:
        labels: Dict[ThreatLevelStatus,str] = {
            ThreatLevelStatus.LOW: "Düşük",
            ThreatLevelStatus.MEDIUM: "Orta",
            ThreatLevelStatus.HIGH: "Yüksek",
            ThreatLevelStatus.CRITICAL: "Kritik"
        }

        return labels[self]
