#!/usr/bin/env python3
"""Unit tests for scripts/eml_to_md.py (dossier-project; stdlib only, no network).

    python3 scripts/test_eml_to_md.py
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from email.message import EmailMessage

HERE = os.path.dirname(os.path.abspath(__file__))
EML_TO_MD = os.path.join(HERE, "eml_to_md.py")


class EmlToMdTests(unittest.TestCase):
    def _build_sample_eml(self, tmpdir: str) -> tuple[str, bytes]:
        msg = EmailMessage()
        msg["Subject"] = "Test"
        msg.set_content(
            "Nachricht\n"
            "<https://example.org/beleg>\n"
            "person@example.org <mailto:person@example.org>"
        )
        msg.add_attachment(
            b"", maintype="application", subtype="octet-stream", filename="leer.bin"
        )
        msg.add_attachment(
            b"inline",
            maintype="image",
            subtype="png",
            filename="bild.png",
            disposition="inline",
            cid="<bild>",
        )
        msg.add_attachment(EmailMessage(), filename="weitergeleitet.eml")
        raw = msg.as_bytes()
        path = os.path.join(tmpdir, "test.eml")
        with open(path, "wb") as fh:
            fh.write(raw)
        return path, raw

    def test_attachment_hashes_and_inline_handling(self) -> None:
        with tempfile.TemporaryDirectory(prefix="eml-test-") as tmpdir:
            path, raw = self._build_sample_eml(tmpdir)
            res = subprocess.run(
                [sys.executable, EML_TO_MD, path],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn(hashlib.sha256(b"").hexdigest(), res.stderr)
            self.assertIn(hashlib.sha256(b"inline").hexdigest(), res.stderr)
            self.assertIn(hashlib.sha256(raw).hexdigest(), res.stderr)
            self.assertNotIn("bild.png", res.stdout)

    def test_no_fabricated_hash_for_non_byte_mime_attachment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="eml-test-") as tmpdir:
            path, _ = self._build_sample_eml(tmpdir)
            res = subprocess.run(
                [sys.executable, EML_TO_MD, path],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            fwd_lines = [
                ln for ln in res.stderr.splitlines() if "weitergeleitet.eml" in ln
            ]
            self.assertTrue(fwd_lines, res.stderr)
            self.assertNotIn(hashlib.sha256(b"").hexdigest(), fwd_lines[0])

    def test_preserves_standalone_link_and_strips_redundant_mailto(self) -> None:
        with tempfile.TemporaryDirectory(prefix="eml-test-") as tmpdir:
            path, _ = self._build_sample_eml(tmpdir)
            res = subprocess.run(
                [sys.executable, EML_TO_MD, path],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("<https://example.org/beleg>", res.stdout)
            self.assertIn("person@example.org", res.stdout)
            self.assertNotIn("mailto:", res.stdout)

    def test_no_header_flag_omits_outer_header(self) -> None:
        with tempfile.TemporaryDirectory(prefix="eml-test-") as tmpdir:
            path, _ = self._build_sample_eml(tmpdir)
            res = subprocess.run(
                [sys.executable, EML_TO_MD, path, "--no-header"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("Betreff:", res.stdout)
            self.assertIn("Nachricht", res.stdout)


if __name__ == "__main__":
    unittest.main()
