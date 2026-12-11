"""Testy modułu events oparte na jego dokumentacji (docstringach)."""
import inspect
import os
import unittest

import events

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "data", "auth_l11.log")


class WeightsAndHierarchy(unittest.TestCase):
    def test_weights(self):
        self.assertEqual(events.Event.WEIGHT, 1)
        self.assertEqual(events.FailedLogin.WEIGHT, 3)
        self.assertEqual(events.InvalidUserLogin.WEIGHT, 5)
        self.assertEqual(events.AcceptedLogin.WEIGHT, 1)

    def test_hierarchy(self):
        self.assertTrue(issubclass(events.LoginEvent, events.Event))
        self.assertTrue(issubclass(events.FailedLogin, events.LoginEvent))
        self.assertTrue(issubclass(events.InvalidUserLogin, events.FailedLogin))
        self.assertTrue(issubclass(events.AcceptedLogin, events.LoginEvent))
        self.assertFalse(issubclass(events.AcceptedLogin, events.FailedLogin))


class Fields(unittest.TestCase):
    def test_values(self):
        e = events.LoginEvent("Sep 12 08:14:22", "10.0.0.55", "admin")
        self.assertEqual((e.timestamp, e.address, e.user),
                         ("Sep 12 08:14:22", "10.0.0.55", "admin"))

    def test_read_only(self):
        e = events.InvalidUserLogin("Sep 12 08:14:22", "10.0.0.55", "x")
        for name in ("timestamp", "address", "user"):
            with self.assertRaises(AttributeError, msg=name):
                setattr(e, name, "zmienione")
            self.assertNotEqual(getattr(e, name), "zmienione")


class Description(unittest.TestCase):
    def test_event(self):
        self.assertEqual(events.Event("Sep 12 08:14:22", "10.0.0.55").description(),
                         "Sep 12 08:14:22 10.0.0.55 Event (waga 1)")

    def test_each_class(self):
        for cls, weight in ((events.FailedLogin, 3), (events.InvalidUserLogin, 5),
                            (events.AcceptedLogin, 1)):
            e = cls("Sep 12 08:14:22", "10.0.0.55", "admin")
            self.assertEqual(e.description(),
                             f"Sep 12 08:14:22 10.0.0.55 {cls.__name__} "
                             f"(waga {weight}) user=admin")

    def test_subclass_name_without_own_method(self):
        class Special(events.FailedLogin):
            pass
        self.assertIn(" Special (waga 3) ",
                      Special("t1 t2 t3", "a", "u").description())


class Create(unittest.TestCase):
    def test_mapping(self):
        for category, cls in (("nieudane logowanie", events.FailedLogin),
                              ("nieistniejace konto", events.InvalidUserLogin),
                              ("udane logowanie", events.AcceptedLogin)):
            e = events.create(("Sep 12 08:14:22", category, "u", "1.2.3.4"))
            self.assertIs(type(e), cls)
            self.assertEqual((e.user, e.address), ("u", "1.2.3.4"))


class Ordering(unittest.TestCase):
    def test_month_boundary(self):
        late_sep = events.Event("Sep 30 23:59:59", "a")
        early_oct = events.Event("Oct  1 00:00:00", "a")
        self.assertTrue(late_sep < early_oct)
        self.assertEqual(sorted([early_oct, late_sep]), [late_sep, early_oct])

    def test_single_digit_day(self):
        self.assertTrue(events.Event("Sep  9 10:00:00", "a") <
                        events.Event("Sep 10 09:00:00", "a"))


class FromFile(unittest.TestCase):
    def test_generator(self):
        result = events.from_file(LOG)
        self.assertTrue(inspect.isgenerator(result))
        found = list(result)
        self.assertEqual(len(found), 27)
        self.assertTrue(all(isinstance(e, events.LoginEvent) for e in found))


if __name__ == "__main__":
    unittest.main()
