import unittest,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('contact_patterns',Path(__file__).resolve().parents[1]/'tools/contact-redaction/patterns.py')
patterns=importlib.util.module_from_spec(spec);spec.loader.exec_module(patterns)
class ContactPatterns(unittest.TestCase):
 def test_contacts(self):
  for value in ['test@example.invalid','test&#64;example.invalid','test%40example.invalid','01234 567890','+44 (0) 1234 567890','Phone 123456']:
   self.assertIn('###',patterns.redact(value)[0],value)
 def test_dates_and_numbers_remain(self):
  value='24 December 2025, 19:30; 0.1234567890; GR 304067; ../images/!cid_test@Computer.jpg'
  self.assertEqual(patterns.redact(value)[0],value)
