import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from main import keygen,encrypt,decrypt,Share
from cryptography.fernet import InvalidToken

class SecurityTests(unittest.TestCase):
    def test_roundtrip(self):
        with TemporaryDirectory() as d:
            d=Path(d); keygen(d/'key'); keygen(d/'wrong'); (d/'file').write_bytes(b'hello'); encrypt(d/'file',d/'enc',d/'key')
            self.assertEqual(decrypt(d/'enc',d/'key'),b'hello')
            with self.assertRaises(InvalidToken): decrypt(d/'enc',d/'wrong')
    def test_expiry(self):
        s=Share(b'abc','test.txt',5,now=10); self.assertTrue(s.valid(s.token,now=14)); self.assertFalse(s.valid(s.token,now=15)); self.assertFalse(s.valid('wrong',now=11))
