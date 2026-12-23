import numpy as np
import pytest
from pydantic import ValidationError

from app import comparison
from app.comparison import compare_models, evaluate_selected
from app.schemas import CLASSIFIERS, ComparisonConfig, ExperimentConfig
from app.training import train_experiment

CONFIG = dict(target='y', predictors=['x'], roles={'x': 'Numérica', 'y': 'Categórica nominal'}, task='classification', model='logistic_regression', positive_class='si')


@pytest.fixture
def path(tmp_path):
    # 5 % positives; integer values keep leaves mixed, so trees cannot isolate rows.
    rng = np.random.default_rng(0)
    file = tmp_path / 'data.csv'
    file.write_text('x,y\n' + ''.join(f'{round(rng.normal(1.5 if i % 20 == 0 else 0))},{"si" if i % 20 == 0 else "no"}\n' for i in range(1000)), encoding='utf-8')
    return file


@pytest.mark.parametrize('model', sorted(CLASSIFIERS))
def test_weighting_raises_minority_recall_in_every_classifier(path, model):
    plain = train_experiment(path, ExperimentConfig(**{**CONFIG, 'model': model}))
    weighted = train_experiment(path, ExperimentConfig(**{**CONFIG, 'model': model}, class_weight='balanced'))
    assert plain['model_parameters']['class_weight'] is None
    assert weighted['model_parameters']['class_weight'] == weighted['config']['class_weight'] == 'balanced'
    assert weighted['metrics']['recall_positive'] > plain['metrics']['recall_positive']
    assert weighted['sizes'] == plain['sizes'] and weighted['baseline'] == plain['baseline']


def test_cv_weights_every_candidate_and_the_final_evaluation(path, tmp_path, monkeypatch):
    built, original = [], comparison.estimator

    def capture(config):
        built.append(original(config))
        return built[-1]

    monkeypatch.setattr(comparison, 'estimator', capture)
    settings = ComparisonConfig(experiment=ExperimentConfig(**CONFIG, class_weight='balanced'), models=['logistic_regression', 'decision_tree_classifier'])
    assert compare_models(path, settings, tmp_path)['class_weight'] == 'balanced'
    assert len(built) == 6 and all(model.class_weight == 'balanced' for model in built)
    (tmp_path / 'selection.txt').write_text('decision_tree_classifier', encoding='utf-8')
    assert evaluate_selected(path, settings, tmp_path)['model_parameters']['class_weight'] == 'balanced'


def test_regression_rejects_class_weight():
    with pytest.raises(ValidationError, match='solo se aplica a clasificación'):
        ExperimentConfig(**{**CONFIG, 'task': 'regression', 'model': 'linear_regression', 'positive_class': None}, class_weight='balanced')
