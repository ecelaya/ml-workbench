import pytest

from app import client_budget as module, config
from app.client_budget import ClientBudget, client_key
from conftest import post_csv


def scope(client='203.0.113.7', **headers):
    return {'client': (client, 1), 'headers': [(k.replace('_', '-').encode(), v.encode()) for k, v in headers.items()]}


@pytest.fixture
def clock(monkeypatch):
    now = [1000.]
    monkeypatch.setattr(module.time, 'monotonic', lambda: now[0])
    return now


def test_only_the_trusted_header_identifies_clients(monkeypatch):
    monkeypatch.setattr(config, 'CLIENT_IP_HEADER', '')
    assert client_key(scope()) == '203.0.113.7'
    assert client_key(scope(x_forwarded_for='1.1.1.1')) is None
    monkeypatch.setattr(config, 'CLIENT_IP_HEADER', 'cf-connecting-ip')
    assert client_key(scope('10.0.0.1', x_forwarded_for='6.6.6.6', cf_connecting_ip='198.51.100.4')) == '198.51.100.4'
    assert client_key(scope(cf_connecting_ip='2001:db8::1')) == client_key(scope(cf_connecting_ip='2001:db8::ffff')) == '2001:db8::/64'


def test_job_count_and_occupancy_are_limited_per_client(clock, monkeypatch):
    monkeypatch.setattr(config, 'CLIENT_WINDOW_SECONDS', 100)
    monkeypatch.setattr(config, 'CLIENT_MAX_JOBS', 2)
    monkeypatch.setattr(config, 'CLIENT_BUSY_SECONDS', 50)
    budget = ClientBudget()
    budget.record('a', 1)
    assert budget.wait_seconds('a') == 0
    clock[0] += 10
    budget.record('a', 1)
    assert budget.wait_seconds('a') == 90  # Until the first job leaves the window.
    assert budget.wait_seconds('b') == 0
    budget.record('b', 60)
    assert budget.wait_seconds('b') == 100
    clock[0] += 90
    assert budget.wait_seconds('a') == 0
    clock[0] += 10
    assert budget.wait_seconds('b') == 0 and not budget.jobs
    assert budget.wait_seconds(None) == 0


def test_http_limit_rejects_before_reading_and_ignores_busy_rejections(client, base_config, monkeypatch):
    from app.main import training_lock
    monkeypatch.setattr(config, 'CLIENT_MAX_JOBS', 1)
    assert training_lock.acquire()
    try:
        assert 'en curso' in post_csv(client, 'x', base_config).json()['detail']
    finally:
        training_lock.release()
    assert post_csv(client, 'x,category,target\n1,a,0', base_config).status_code == 422
    limited = post_csv(client, 'x,category,target\n1,a,0', base_config)
    assert limited.status_code == 429 and 'límite de uso' in limited.json()['detail']
    assert int(limited.headers['retry-after']) > 0
    assert client.get('/health').status_code == 200
