import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import server

class CoordinationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.dbpatch=patch.object(server,'DB',Path(self.tmp.name)/'test.sqlite3')
        self.dbpatch.start()
    def tearDown(self):
        self.dbpatch.stop();self.tmp.cleanup()
    def test_districts(self):
        self.assertEqual(len(server.DISTRICTS),39)
    def test_report_lifecycle(self):
        # Test kaydı yalnızca geçici test veritabanına yazılır.
        id=server.create_report({'district':'Fatih','category':'Diğer','note':'Test kaydı'})
        self.assertEqual(server.snapshot()['reports'][0]['status'],'Açık')
        self.assertEqual(server.close_report(id),1)
        self.assertEqual(server.snapshot()['reports'][0]['status'],'Kapalı')
    def test_invalid_report(self):
        with self.assertRaises(ValueError):
            server.create_report({'district':'Yok','category':'Diğer','note':'Test'})
    def test_afad_normalization(self):
        with patch.object(server,'fetch',return_value=[{'eventID':'1','location':'Test','date':'2026-01-01T00:00:00'}]):
            self.assertEqual(server.quakes()[0]['eventID'],'1')
if __name__=='__main__':unittest.main()
