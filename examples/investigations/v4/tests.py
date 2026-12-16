"""Run the foundation unit tests from the framework root."""
from pathlib import Path
import sys
import unittest

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'review/core-investigations'))
if __name__=='__main__':
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(m)
        for m in ['evidence_test','timeline_test','inventory_test','test_consolidate'])
    result=unittest.TextTestRunner().run(suite)
    sys.exit(0 if result.wasSuccessful() and result.testsRun else 1)
