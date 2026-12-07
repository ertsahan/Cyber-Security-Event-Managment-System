from implementations.PhishingIncident import PhishingIncident
from base.IncidentBase import IncidentBase
import unittest
"""Test snııfımız"""
class TestIncident (unittest.TestCase):
    """ohising olayı test fonksiyonumuz"""
    def test_phishing_incident(self):
        phishing = PhishingIncident(
            incident_id=1,
            asset_id=101,
            description="Şüpheli e-posta tespit edildi",
            sender_email="test@deneme.com",
            email_subject="Hesabınızı doğrulayın",
            suspicious_link="https://deneme.com",
            has_suspicious_link=True)
        self.assertEqual(phishing.incident_id, 1) 
        self.assertEqual(phishing.sender_email, "test@example.com")
        