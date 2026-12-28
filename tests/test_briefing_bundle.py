from io import BytesIO
import json
import unittest
from zipfile import ZipFile

from tools.briefing_bundle import routes, select


class BundleTests(unittest.TestCase):
    def test_switch_and_fallback(self):
        table = routes({key: {"briefing": ref} for key, ref in (
            ("GDI5B.MAP", "GDI5B"), ("GDI5C.MAP", "GDI5B"), ("FSNOD03.MAP", "FSNOD03"))})
        with ZipFile(BytesIO(), "w") as archive:
            archive.writestr("maps.json", json.dumps(table))
            for ref in set(table.values()):
                archive.writestr(ref+".txt", ref)
                archive.writestr(ref+".shp", "font-"+ref)
            for key in ("gdi5c.map", "FSNOD03.MAP", "custom.map", "GDI5B.MAP"):
                ref = table.get(key.upper())
                expected = (ref.encode(), b"font-"+ref.encode()) if ref else None
                self.assertEqual(select(archive, key), expected)

    def test_ambiguous_keys(self):
        record = {"briefing": "A"}
        with self.assertRaises(ValueError):
            routes({"A.MAP": record, "a.map": record})
