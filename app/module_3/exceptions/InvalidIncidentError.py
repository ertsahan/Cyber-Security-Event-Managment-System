from exceptions.IncidentException import IncidentException
"""Geçersiz olay sisteme girildiğinde çalışacak sınıf"""
class InvalidIncidentError (IncidentException):
    def __init__(self, mesaj=None):
        super().__init__(mesaj, error_code="INVALID_INCIDENT_ERROR")