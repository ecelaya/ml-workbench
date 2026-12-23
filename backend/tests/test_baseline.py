import numpy as np
import pandas as pd
import pytest

from app.baseline import baseline_metrics, describe_baseline, fit_baseline
from app.comparison import compare_models
from app.schemas import ComparisonConfig, ExperimentConfig
from app.training import train_experiment


def imbalanced(tmp_path):
    rng = np.random.default_rng(0)
    path = tmp_path / 'data.csv'
    path.write_text('x,y\n' + ''.join(f'{rng.random()},{"si" if i % 20 == 0 else "no"}\n' for i in range(400)), encoding='utf-8')
    return path


CONFIG = dict(target='y', predictors=['x'], roles={'x': 'Numérica', 'y': 'Categórica nominal'}, task='classification', model='logistic_regression', positive_class='si')


def test_noise_on_imbalanced_target_does_not_beat_the_reference(tmp_path):
    result = train_experiment(imbalanced(tmp_path), ExperimentConfig(**CONFIG))
    reference = result['baseline']
    assert (reference['strategy'], reference['value']) == ('majority_class', 'no')
    assert reference['metrics']['accuracy'] == result['metrics']['accuracy'] == .95
    assert reference['metrics']['roc_auc'] == .5
    assert reference['metrics']['recall_positive'] == 0
    assert set(reference['metrics']) == set(result['metrics'])


def test_cv_reference_uses_the_same_folds_and_never_ranks(tmp_path):
    settings = ComparisonConfig(experiment=ExperimentConfig(**CONFIG), models=['logistic_regression', 'decision_tree_classifier'], primary_metric='accuracy')
    result = compare_models(imbalanced(tmp_path), settings, tmp_path)
    accuracy = result['baseline']['metrics']['accuracy']
    assert accuracy['valid_folds'] == 3 and accuracy['mean'] == pytest.approx(.95, abs=.01)
    assert result['baseline']['metrics']['precision_positive']['mean'] is None  # Undefined, not zero.
    assert {row['model'] for row in result['models']} == set(settings.models)
    assert result['best_model'] in settings.models


def test_regression_reference_is_the_train_mean_not_the_test_mean():
    train, test = pd.Series([1., 2., 3.]), pd.Series([10., 12.])
    model = fit_baseline(train, 'regression')
    assert describe_baseline(model, 'regression') == {'strategy': 'train_mean', 'value': 2.}
    metrics = baseline_metrics(train, np.zeros((2, 1)), test, 'regression')
    assert metrics['mae'] == 9 and metrics['r2'] < 0
