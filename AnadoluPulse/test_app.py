import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import app as module

class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.old=module.DB
        module.DB=Path(self.tmp.name)/'test.sqlite3'
        self.client=module.app.test_client()
        module.cache.clear()
    def tearDown(self):
        module.DB=self.old
        self.tmp.cleanup()
    def test_pages_and_counts(self):
        self.assertEqual(self.client.get('/').status_code,200)
        p=self.client.post('/api/presence',json={'token':'test-session-123456789'}).json
        self.assertEqual(p,{'views':1,'active':1})
        self.assertEqual(self.client.get('/hakkinda').status_code,200)
    def test_source_failure_is_visible(self):
        with patch.object(module,'fetch',side_effect=OSError('offline')):
            data=self.client.get('/api/overview').json
        self.assertIsNotNone(data['weather']['error'])
        self.assertEqual(data['quakes']['data'],[])
        self.assertIsNone(data['quakes']['updated'])
    def test_presence_rejects_empty(self):
        self.assertEqual(self.client.post('/api/presence',json={}).status_code,400)

if __name__=='__main__': unittest.main()
