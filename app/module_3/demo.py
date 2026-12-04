from implementations.MalwareIncident import MalwareIncident
from implementations.enums.ThreatLevelStatus import ThreatLevelStatus

malware = MalwareIncident(incident_id=1,
    asset_id=101,
    description="Zararlı yazılım tespit edildi",
    file_hash="ABC123",
    malware_name="Trojan",
    threat_level=ThreatLevelStatus.CRITICAL)

print(malware.calculate_priority())
print(malware.get_details())

malware.threat_level = ThreatLevelStatus.HIGH

print(malware.calculate_priority())
print(malware.priority)