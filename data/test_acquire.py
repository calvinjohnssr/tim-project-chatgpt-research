"""Offline acquisition regression fixtures; no network or real data."""
import hashlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch
import acquire

class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.payload = b"synthetic BAO fixture"
        self.lock = dict(id="fixture", url="https://raw.githubusercontent.com/example/data/"+"a"*40+"/file",
                         sha256=hashlib.sha256(self.payload).hexdigest(), bytes=len(self.payload),
                         citation="synthetic", license="synthetic", release="fixture")
        self.output = self.root / "output"

    def run_fixture(self, payload=None):
        lockfile = self.root / "lock.json"
        lockfile.write_text(json.dumps(self.lock))
        with patch.object(acquire.sys, "argv", ["acquire.py", str(lockfile), str(self.output)]), \
             patch.object(acquire.urllib.request, "build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(self.payload if payload is None else payload)
            acquire.main()

    def test_malformed_raw_url(self):
        self.lock["url"] = "https://raw.githubusercontent.com/example"
        with self.assertRaises(ValueError):
            self.run_fixture()

    def test_success_preserves_different_existing(self):
        self.output.mkdir()
        target = self.output / "fixture"
        target.write_bytes(b"prior")
        with self.assertRaises(FileExistsError):
            self.run_fixture()
        self.assertEqual(target.read_bytes(), b"prior")

    def test_identical_existing_is_idempotent(self):
        self.run_fixture()
        target = self.output / "fixture"
        before = target.stat().st_ino
        self.run_fixture()
        self.assertEqual(target.stat().st_ino, before)
        self.assertEqual(target.read_bytes(), self.payload)

    def test_valid(self):
        self.run_fixture()
        self.assertEqual((self.output / "fixture").read_bytes(), self.payload)

    def test_bad_hash(self):
        self.lock["sha256"] = "0"*64
        with self.assertRaises(ValueError):
            self.run_fixture()
        self.assertFalse((self.output / "fixture").exists())
        self.assertFalse((self.output / "fixture.partial").exists())

    def test_truncated(self):
        with self.assertRaises(ValueError):
            self.run_fixture(self.payload[:-1])
        self.assertFalse((self.output / "fixture.partial").exists())

    def test_oversized(self):
        with self.assertRaises(ValueError):
            self.run_fixture(self.payload+b"x")
        self.assertFalse((self.output / "fixture.partial").exists())

    def test_mutable_ref(self):
        self.lock["url"] = "https://raw.githubusercontent.com/example/data/main/file"
        with self.assertRaises(ValueError):
            self.run_fixture()

    def test_unapproved_host(self):
        self.lock["url"] = "https://example.org/file"
        with self.assertRaises(ValueError):
            self.run_fixture()

    def test_failed_download_preserves_existing(self):
        self.output.mkdir()
        target = self.output / "fixture"
        target.write_bytes(b"prior")
        with self.assertRaises(ValueError):
            self.run_fixture(b"bad")
        self.assertEqual(target.read_bytes(), b"prior")

if __name__ == "__main__":
    unittest.main(verbosity=2)
