from exceptions.IncidentException import IncidentException

"""bu sınıf olay bulunmadığı zaman devreye girer"""
class IncidentNotFoundError(IncidentException):
    def __init__(self, mesaj=None):
        super().__init__(mesaj, error_code="INCIDENT_NOT_FOUND")