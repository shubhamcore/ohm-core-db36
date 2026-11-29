"""Synthetic verifier tests. No values here assert that a real prototype exists."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_physical_record import assess, evidence, CHECKS

def fixture():
    return {'schemaVersion':1,'createdAt':'2026-11-29T12:00:00Z','electricalCertification':False,
            'measurements':{'width':'480','height':'860','depth':'145','doorInside':'121','highestProjection':'110.1','doorUncertainty':'1','projectionUncertainty':'1','swing':'110'},'checks':{k:True for k in CHECKS}}

class PhysicalRecordTests(unittest.TestCase):
    def test_example_record_is_complete_but_not_independently_verified(self):
        report=assess(fixture())
        self.assertEqual(report['status'],'record_complete')
        self.assertAlmostEqual(report['conservative_gap_mm'],8.9)
        self.assertFalse(report['independent_physical_verification'])
        self.assertFalse(report['electrical_certification'])
    def test_blank_template_fails(self):
        record=fixture();record['measurements']={}
        self.assertEqual(assess(record)['status'],'incomplete_or_rework')
    def test_no_certificate_or_false_checkbox_can_satisfy_record(self):
        record=fixture();record['electricalCertification']=True
        record['checks']['cycles']=False
        self.assertGreaterEqual(len(assess(record)['errors']),2)
    def test_impossible_datum_or_zero_uncertainty_fails(self):
        for key,value in [('doorInside','200'),('doorUncertainty','0'),('swing','180'),('highestProjection',True)]:
            record=fixture();record['measurements'][key]=value
            self.assertEqual(assess(record)['status'],'incomplete_or_rework')
    def test_malformed_nested_data_fails_without_becoming_evidence(self):
        for record in [None, [], {'measurements':None,'checks':[],'createdAt':None}]:
            self.assertEqual(assess(record)['status'],'incomplete_or_rework')
    def test_missing_photos_and_video_are_explicit(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            files,errors=evidence(Path(folder))
        self.assertEqual(files,[]);self.assertEqual(len(errors),9)

if __name__=='__main__':unittest.main()
