"""Run with python -m unittest -v."""
import unittest
from pydantic import ValidationError
from invoice import Invoice, Workspace


def fixture():
    return dict(name='fictional.pdf', approved=True, sample=True,
                fields=['Paper Studio','0012','2024-02-29','0.10','0.20','0.30'],
                currency='USD', lines=[dict(text='Total 0.30',page=0,y=50)],
                refs=[-1]*5+[0], images=['data:image/jpeg;base64,/9j/2Q=='],ocrPages=[])


class InvoiceTests(unittest.TestCase):
    def setUp(self):
        self.row=fixture()

    def reject(self):
        with self.assertRaises(ValidationError):
            Invoice.model_validate(self.row)

    def test_decimal_arithmetic(self):
        self.assertEqual(Invoice(**self.row).fields[-1], '0.30')

    def test_preserve_identifier(self):
        self.assertEqual(Invoice(**self.row).fields[1], '0012')

    def test_draft_can_be_incomplete(self):
        self.row.update(approved=False, fields=['']*6)
        self.assertFalse(Invoice(**self.row).approved)

    def test_difference_of_one_cent(self):
        self.row['fields'][5]='0.31'
        self.reject()

    def test_invalid_leap_date(self):
        self.row['fields'][2]='2025-02-29'
        self.reject()

    def test_invalid_amounts(self):
        for value in ('-0.1','NaN','0.100','1e-1','0,10'):
            with self.subTest(value=value):
                self.row['fields'][3]=value
                self.reject()

    def test_invalid_page_reference(self):
        self.row['lines'][0]['page']=1
        self.reject()

    def test_invalid_line_reference(self):
        self.row['refs'][0]=1
        self.reject()

    def test_currency_format(self):
        self.row['currency']='usd'
        self.reject()

    def test_unknown_fields(self):
        self.row['extra']=True
        self.reject()

    def test_limit(self):
        with self.assertRaises(ValidationError):
            Workspace(version=0,docs=[fixture() for _ in range(14)])

    def test_empty_is_not_uninitialized(self):
        self.assertEqual(Workspace(version=1,docs=[]).docs,[])
        self.assertIsNone(Workspace(version=0,docs=None).docs)
