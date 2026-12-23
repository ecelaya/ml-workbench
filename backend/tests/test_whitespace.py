"""CSV cells follow the EDA policy: surrounding whitespace is not significant."""
from app.schemas import ExperimentConfig
from conftest import post_csv


def test_spaces_after_separator_train_as_the_same_values(client):
    rows = ''.join(f' {i}, {"low" if i % 3 else "high "},{" si" if i % 4 == 0 else "si" if i % 2 else "no "}\n' for i in range(60))
    config = ExperimentConfig(target='y', predictors=['x', 'c'], roles={'x': 'Numérica', 'c': 'Categórica ordinal', 'y': 'Categórica nominal'},
                              task='classification', model='logistic_regression', positive_class=' si',
                              preprocessing={'variables': {'c': {'encoding': 'ordinal', 'ordinal_categories': ['low', 'high ']}}})
    response = post_csv(client, 'x,c,y\n' + rows, config)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body['task_type'] == 'binary' and body['classes'] == ['no', 'si'] and body['positive_class'] == 'si'


def test_predictors_excluded_in_preprocessing_may_be_omitted_from_csv(client):
    rows = ''.join(f'{i},{i % 2}\n' for i in range(40))
    config = ExperimentConfig(target='y', predictors=['x', 'secret'], roles={'x': 'Numérica', 'secret': 'Categórica nominal', 'y': 'Categórica nominal'},
                              task='classification', model='logistic_regression', positive_class='1', preprocessing={'variables': {'secret': {'encoding': 'exclude'}}})
    response = post_csv(client, 'x,y\n' + rows, config)
    assert response.status_code == 200, response.text
    assert response.json()['pipeline_summary']['discarded_predictors'][0]['variable'] == 'secret'
    missing = post_csv(client, 'y\n' + ''.join(f'{i % 2}\n' for i in range(40)), config)
    assert missing.status_code == 422 and 'no existe' in missing.json()['detail']
