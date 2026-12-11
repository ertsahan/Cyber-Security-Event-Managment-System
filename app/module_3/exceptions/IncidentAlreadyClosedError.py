from exceptions.IncidentException import IncidentException

"""Kapatılmış bir olaya tekrar müdahale etmek için oluşturulan sınıf"""
class IncidentAlreadyClosedError(IncidentException):
    def __init__(self, mesaj=None):
            super().__init__(mesaj, error_code="INCIDENT_ALREADY_CLOSED")