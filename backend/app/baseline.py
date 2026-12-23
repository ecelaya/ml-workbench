"""Reference that ignores every predictor: majority class or mean of train."""
import numpy as np
from sklearn.dummy import DummyClassifier, DummyRegressor

from .evaluation import evaluate


def fit_baseline(y, task):
    # 'prior' predicts the majority class and gives constant probabilities (ROC-AUC 0.5).
    model = DummyClassifier(strategy='prior') if task == 'classification' else DummyRegressor(strategy='mean')
    return model.fit(np.zeros((len(y), 1)), y)


def describe_baseline(model, task):
    if task == 'classification':
        return {'strategy': 'majority_class', 'value': str(model.classes_[int(np.argmax(model.class_prior_))])}
    return {'strategy': 'train_mean', 'value': float(np.ravel(model.constant_)[0])}


def baseline_metrics(y_train, X_eval, y_eval, task, positive_class=None, undefined_nan=False):
    metrics = evaluate(fit_baseline(y_train, task), X_eval, y_eval, task, positive_class, undefined_nan)['metrics']
    return {name: value if value is not None and np.isfinite(value) else None for name, value in metrics.items()}
