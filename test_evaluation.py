"""Run with python -m unittest -v test_evaluation. No stored pickle is loaded."""
import unittest
from unittest.mock import patch

import pandas as pd
from sklearn.preprocessing import LabelEncoder

from evaluate_models import FEATURES, TARGETS, evaluate, fixture, split


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()

    def test_duplicate_vectors_stay_together(self):
        repeated = pd.concat([self.data, self.data], ignore_index=True)
        train, test = split(repeated)
        overlap = train.merge(test, on=FEATURES)
        self.assertTrue(overlap.empty)
        self.assertEqual(len(train) + len(test), len(repeated))

    def test_results_are_repeatable_and_account_for_every_row(self):
        report = evaluate(self.data)
        self.assertEqual(report, evaluate(self.data))
        self.assertEqual(report['train_rows'] + report['test_rows'], 120)
        for target in TARGETS:
            for model in ('majority', 'forest'):
                result = report[target][model]
                self.assertEqual(sum(map(sum, result['confusion'])), report['test_rows'])
                self.assertEqual(len(result['recall']), len(report[target]['labels']))
                self.assertTrue(0 <= result['macro_f1'] <= 1)

    def test_unknown_categories_are_not_fitted_on_test_data(self):
        _, test = split(self.data)
        self.data.loc[test.index[0], 'Primary_Symptom'] = 'holdout-only'
        with self.assertRaisesRegex(ValueError, 'unseen'):
            evaluate(self.data)

    def test_missing_values_fail_before_training(self):
        self.data.loc[0, 'Age'] = None
        with self.assertRaisesRegex(ValueError, 'Missing'):
            evaluate(self.data)

    def test_single_class_is_rejected(self):
        self.data[TARGETS[0]] = 'constant'
        with self.assertRaisesRegex(ValueError, 'coverage'):
            evaluate(self.data)

    def test_app_feature_order_and_unknown_input(self):
        # Exercise the existing application adapter without deserializing artifacts.
        encoder = LabelEncoder().fit(['alpha', 'beta'])
        with patch('joblib.load', return_value=encoder):
            from backend.preprocess import preprocess_input
        row = preprocess_input(10, 36, 70, 1, ' beta ', 2)
        self.assertEqual(list(row.columns), FEATURES)
        self.assertEqual(row.iloc[0].tolist(), [10, 36, 70, 1, 1, 2])
        with self.assertRaisesRegex(ValueError, 'Unknown symptom'):
            preprocess_input(10, 36, 70, 1, 'unseen', 2)
