"""Offline two-target benchmark. No saved models or patient data are required."""
from argparse import ArgumentParser
import json

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, f1_score, recall_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import LabelEncoder

FEATURES = ['Age', 'Temperature_C', 'Heart_Rate', 'Pain_Level',
            'Primary_Symptom', 'Duration_Days']
TARGETS = ['Triage_Level', 'Recommended_Department']


def fixture():
    """Artificial categories and arbitrary labels for plumbing tests only."""
    rows = [[i, 36.0, 70, i % 5, f'code-{i % 3}', i % 4,
             f'class-{i % 3}', f'group-{i % 2}'] for i in range(120)]
    return pd.DataFrame(rows, columns=FEATURES + TARGETS)


def split(frame):
    data = frame[FEATURES + TARGETS].copy()
    if data.isna().any().any():
        raise ValueError('Missing feature or target')
    data['Primary_Symptom'] = data['Primary_Symptom'].str.strip()
    if data['Primary_Symptom'].isna().any() or (data['Primary_Symptom'] == '').any():
        raise ValueError('Invalid category')
    groups = data.groupby(FEATURES, sort=False).ngroup()
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train, test = next(splitter.split(data, groups=groups))
    return data.iloc[train].copy(), data.iloc[test].copy()


def evaluate(frame):
    train, test = split(frame)
    key = 'Primary_Symptom'
    encoder = LabelEncoder().fit(train[key])
    if not test[key].isin(encoder.classes_).all():
        raise ValueError('Holdout contains unseen symptom categories')
    for part in (train, test):
        part[key] = encoder.transform(part[key])
    report = {'train_rows': len(train), 'test_rows': len(test)}
    for target in TARGETS:
        labels = sorted(train[target].unique().tolist())
        if len(labels) < 2 or set(labels) != set(test[target]):
            raise ValueError(f'Insufficient class coverage for {target}')
        report[target] = {'labels': labels}
        for name, model in [('majority', DummyClassifier(strategy='most_frequent')),
                            ('forest', RandomForestClassifier(n_estimators=100, random_state=42))]:
            model.fit(train[FEATURES], train[target])
            predicted = model.predict(test[FEATURES])
            actual = test[target]
            report[target][name] = {
                'macro_f1': f1_score(actual, predicted, average='macro'),
                'recall': recall_score(actual, predicted, labels=labels, average=None).tolist(),
                'confusion': confusion_matrix(actual, predicted, labels=labels).tolist(),
            }
    return report


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--csv', help='Optional approved, non-sensitive evaluation CSV')
    args = parser.parse_args()
    data = pd.read_csv(args.csv) if args.csv else fixture()
    print(json.dumps({'synthetic': not bool(args.csv), **evaluate(data)}, indent=2))
