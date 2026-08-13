#!/usr/bin/env python3
import unittest

raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover("tests")).wasSuccessful())
