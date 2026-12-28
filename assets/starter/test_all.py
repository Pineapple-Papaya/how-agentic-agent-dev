"""跑全部测试，不联网、不用密钥。运行：python -X utf8 test_all.py"""
import sys
import unittest
from pathlib import Path

if __name__ == "__main__":
    here = str(Path(__file__).resolve().parent)
    sys.path.insert(0, here)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(here, "test_[smh]*.py"))
    sys.exit(not result.wasSuccessful())
