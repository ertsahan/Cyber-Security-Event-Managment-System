"""Kapatılmış bir olaya tekrar müdahale etmek için oluşturulan sınıf"""
"""Burda pythonun kendi sınıfı olan excepti kalıtım alıyoruz"""
class IncidentAlreadyClosedError(Exception):
    pass