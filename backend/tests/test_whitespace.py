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
