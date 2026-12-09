from datetime import datetime
class IncidentException(Exception):
    default_message = "Beklenmeyen bir olay hatası oluştu."
    def __init__(self, mesaj=None , error_code="GENERAL_ERROR"):
        if mesaj is None :
            mesaj=self.default_message
        super().__init__(mesaj)
        self.timestamp = datetime.now()
        self.error_code = error_code
    """hataların oluşma zamanını gösteren fonksiyon"""
    def get_timestamp(self):
        return self.timestamp.strftime("%d.%m.%Y %H:%M:%S")    

    """Bu method ile hatalarımız sözlük bçiminde bize yazılacak"""
    def to_dict(self):
        return {
        "message": str(self),
        "error_code": self.error_code,
        "timestamp": self.get_timestamp()
        }
    
        