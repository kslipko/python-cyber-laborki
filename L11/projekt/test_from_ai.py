"""Testy modułu events wygenerowane przez narzędzie AI na podstawie docstringów.

(Odtworzone na potrzeby rozwiązania; oryginału nie było. Pliku nie zmieniamy.)
"""
import unittest

import events


class TestEvents(unittest.TestCase):
    def test_event_creation(self):
        e = events.Event("Sep 12 08:14:22", "10.0.0.55")
        self.assertIsNotNone(e)

    def test_description_returns_string(self):
        e = events.FailedLogin("Sep 12 08:14:22", "10.0.0.55", "admin")
        self.assertIsInstance(e.description(), str)

    def test_failed_login_weight(self):
        self.assertEqual(events.FailedLogin.WEIGHT, 3)

    def test_invalid_user_weight(self):
        self.assertEqual(events.InvalidUserLogin.WEIGHT, 4)

    def test_create_accepted(self):
        e = events.create(("Sep 12 12:01:02", "udane logowanie", "admin",
                           "203.0.113.77"))
        self.assertTrue(isinstance(e, events.LoginEvent))

    def test_timestamp_readonly(self):
        e = events.Event("Sep 12 08:14:22", "10.0.0.55")
        with self.assertRaises(Exception):
            e.timestamp = "Sep 12 09:00:00"

    def test_from_file(self):
        found = list(events.from_file("/home/sluchacz/A3.4_L9/data/auth_l9.log"))
        self.assertEqual(len(found), 27)

    def test_description_format(self):
        e = events.create(("Sep 12 08:41:57", "nieistniejace konto", "test",
                           "198.51.100.23"))
        self.assertEqual(e.description(), "Sep 12 08:41:57 198.51.100.23 "
                         "InvalidUserLogin (waga 5) user=test")


if __name__ == "__main__":
    unittest.main()
