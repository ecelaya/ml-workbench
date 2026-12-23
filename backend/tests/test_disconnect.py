"""A client that leaves must not keep the single training slot busy."""
import asyncio
import json

import httpx
import pytest

from app import config, main
from app.sessions import sessions


@pytest.fixture(autouse=True)
def clear_sessions():
    sessions.entries.clear()
    yield
    for token in list(sessions.entries):
        sessions.remove(token)


def leave_during(monkeypatch, path, request, disconnect=True):
    """Drive the real ASGI stack; disconnect once the job has started."""
    events, started = [], asyncio.Event()

    async def job(*args, **kwargs):
        started.set()
        try:
            await asyncio.sleep(.3 if not disconnect else 30)
            return {'ok': True}
        except asyncio.CancelledError:
            events.append('cancelled')
            assert main.training_lock.locked()  # The permit outlives the child.
            raise

    monkeypatch.setattr(main, 'run_training', job)
    monkeypatch.setattr(main, 'run_job', job)
    body, sent = request.read(), []

    async def scenario():
        pending = [{'type': 'http.request', 'body': body, 'more_body': False}]

        async def receive():
            if pending:
                return pending.pop()
            await started.wait()
            if not disconnect:
                await asyncio.sleep(30)
            return {'type': 'http.disconnect'}

        async def send(message):
            sent.append(message)

        scope = {'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1', 'method': 'POST', 'scheme': 'http', 'path': path, 'raw_path': path.encode(),
                 'query_string': b'', 'root_path': '', 'headers': [(k.lower(), v) for k, v in request.headers.raw], 'client': ('test', 1), 'server': ('test', 80)}
        await asyncio.wait_for(main.app(scope, receive, send), 10)

    asyncio.run(scenario())
    assert not main.training_lock.locked()
    return events, sent


def upload(path, settings):
    return httpx.Request('POST', 'http://test' + path, files={'file': ('d.csv', b'x,category,target\n1,a,b\n')}, data={'config': json.dumps(settings)})


@pytest.mark.parametrize('path', ['/api/experiments', '/api/experiments/cv', '/api/comparisons'])
def test_disconnect_cancels_job_and_discards_session(monkeypatch, base_config, path):
    settings = base_config.model_dump()
    if path != '/api/experiments':
        settings = {'experiment': settings, 'models': ['decision_tree_classifier'] if path.endswith('cv') else ['decision_tree_classifier', 'logistic_regression']}
    events, _ = leave_during(monkeypatch, path, upload(path, settings))
    assert events == ['cancelled']
    assert not sessions.entries


def test_disconnect_during_final_still_consumes_test(monkeypatch, base_config):
    token, directory = sessions.create()
    (directory / 'dataset.csv').write_text('x')
    (directory / 'split.json').write_text('{}')
    from app.schemas import ModelCVConfig
    settings = ModelCVConfig(experiment=base_config, models=[base_config.model])
    sessions.entries[token].update(settings=settings, digest=main.digest(directory / 'dataset.csv'), split_digest=main.digest(directory / 'split.json'))
    sessions.commit(token)
    path = '/api/comparisons/evaluate'
    events, _ = leave_during(monkeypatch, path, httpx.Request('POST', 'http://test' + path, json={'token': token, 'model': base_config.model}))
    assert events == ['cancelled']
    assert sessions.entries[token]['used'] and not directory.exists()


def test_upload_deadline_does_not_apply_while_training(monkeypatch, base_config):
    monkeypatch.setattr(config, 'UPLOAD_TIMEOUT_SECONDS', .1)
    path = '/api/experiments'
    events, sent = leave_during(monkeypatch, path, upload(path, base_config.model_dump()), disconnect=False)
    assert events == [] and sent[0]['status'] == 200
