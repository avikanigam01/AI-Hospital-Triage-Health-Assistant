"""Exercise the real Streamlit entry point without deserializing model files."""
import sys
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest
from app import assess

CASE = dict(age=25, temperature=37.0, heart_rate=72, pain=3, symptom=' Fever ', days=2)
OUTPUT = dict(risk='Urgent', department='Example', confidence=75.0)


class ExplorerTests(unittest.TestCase):
    def test_contract(self):
        fn = Mock(return_value=OUTPUT)
        self.assertEqual(assess(CASE, fn), ('Urgent', 'Example', 75))
        fn.assert_called_once_with(25, 37, 72, 3, 'Fever', 2)

    def test_bad_inputs_never_reach_model(self):
        fn = Mock()
        for field, value in [('age', True), ('age', -1), ('temperature', float('nan')),
                             ('pain', 11), ('heart_rate', 39), ('symptom', ' '), ('days', 1.5)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                assess({**CASE, field: value}, fn)
        fn.assert_not_called()

    def test_invalid_output(self):
        for change in [dict(confidence=101), dict(confidence=float('nan')), dict(risk='')]:
            with self.assertRaises(RuntimeError):
                assess(CASE, Mock(return_value={**OUTPUT, **change}))

    def test_streamlit_submit_and_reset(self):
        with patch.dict(sys.modules, {'backend.predictor': Mock(predict=Mock(return_value=OUTPUT))}):
            ui = AppTest.from_file('app.py').run(timeout=15)
            self.assertFalse(ui.exception)
            self.assertEqual(len(ui.metric), 3)
            ui.button[0].click().run()
            self.assertFalse(ui.exception)
            self.assertEqual(ui.metric[-1].value, 'Example')
            ui.slider[0].set_value(36.5).run()
            self.assertEqual(len(ui.metric), 3)

    def test_missing_model_does_not_leak_details(self):
        broken = Mock(predict=Mock(side_effect=FileNotFoundError('private-path')))
        with patch.dict(sys.modules, {'backend.predictor': broken}):
            ui = AppTest.from_file('app.py').run(timeout=15)
            ui.button[0].click().run()
            self.assertFalse(ui.exception)
            self.assertIn('unavailable', ui.error[0].value)
            self.assertNotIn('private-path', ui.error[0].value)
