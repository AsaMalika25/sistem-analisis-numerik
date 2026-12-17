"""Jalankan suite unittest dan simpan log aktual beserta versi lingkungan."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import io
from pathlib import Path
import platform
import sys
import unittest

import matplotlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'pengujian'), pattern='test_*.py')
    stream = io.StringIO()
    hasil = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    waktu = datetime.now(timezone(timedelta(hours=7))).isoformat(timespec='seconds')
    metadata = (f"Waktu WIB: {waktu}\nPython: {platform.python_version()}\n"
                f"Sistem: {platform.system()}\nNumPy: {np.__version__}\nMatplotlib: {matplotlib.__version__}\n"
                "Perintah: python pengujian/jalankan_uji.py\n\n")
    log = metadata + stream.getvalue()
    tujuan = ROOT / 'hasil/pengujian/unittest.log'
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    tujuan.write_text(log, encoding='utf-8')
    print(log)
    print(f"Log tersimpan: {tujuan}")
    return 0 if hasil.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
