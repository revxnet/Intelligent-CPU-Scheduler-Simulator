import pytest

from app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    return app.test_client()


def valid_processes():
    return [
        {
            'pid': 1,
            'arrival_time': 0,
            'burst_time': 3,
            'priority': 1,
        }
    ]


def test_schedule_returns_named_gantt_and_metric_fields(client):
    response = client.post(
        '/api/schedule',
        json={'algorithm': 'fcfs', 'processes': valid_processes()},
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data['gantt_log'] == [
        {'pid': 1, 'start_time': 0, 'end_time': 3}
    ]
    assert data['results']['1'] == {
        'completion_time': 3,
        'turnaround_time': 3,
        'waiting_time': 0,
    }
    assert data['metrics']['average_waiting_time'] == 0


def test_compare_returns_all_algorithms_in_one_response(client):
    response = client.post(
        '/api/compare',
        json={
            'algorithm': 'rr',
            'processes': valid_processes(),
            'quantum': 2,
        },
    )

    assert response.status_code == 200
    data = response.get_json()
    algorithms = data['algorithms']
    assert set(algorithms) == {
        'fcfs',
        'sjf',
        'srtf',
        'rr',
        'priority',
        'pp',
        'mlfq',
    }
    assert algorithms['rr']['gantt_log'] == [
        {'pid': 1, 'start_time': 0, 'end_time': 3}
    ]
    assert algorithms['rr']['metrics']['average_waiting_time'] == 0
    assert data['selected']['results']['1']['completion_time'] == 3


@pytest.mark.parametrize('quantum', [0, -1, '2', True])
def test_compare_rejects_invalid_quantum(client, quantum):
    response = client.post(
        '/api/compare',
        json={
            'algorithm': 'rr',
            'processes': valid_processes(),
            'quantum': quantum,
        },
    )

    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_compare_rejects_unknown_selected_algorithm(client):
    response = client.post(
        '/api/compare',
        json={
            'algorithm': 'unknown',
            'processes': valid_processes(),
            'quantum': 2,
        },
    )

    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_schedule_rejects_missing_json_body(client):
    response = client.post('/api/schedule')

    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_schedule_rejects_invalid_json(client):
    response = client.post(
        '/api/schedule',
        data='{',
        content_type='application/json',
    )

    assert response.status_code == 400
    assert 'error' in response.get_json()


@pytest.mark.parametrize(
    'payload',
    [
        {'algorithm': 'fcfs', 'processes': []},
        {
            'algorithm': 'fcfs',
            'processes': [{'pid': 1, 'arrival_time': 0, 'burst_time': 3}],
        },
        {
            'algorithm': 'fcfs',
            'processes': [{
                'pid': 1,
                'arrival_time': 'early',
                'burst_time': 3,
                'priority': 1,
            }],
        },
        {
            'algorithm': 'fcfs',
            'processes': [{
                'pid': 1,
                'arrival_time': -1,
                'burst_time': 3,
                'priority': 1,
            }],
        },
        {
            'algorithm': 'fcfs',
            'processes': [{
                'pid': 1,
                'arrival_time': 0,
                'burst_time': 0,
                'priority': 1,
            }],
        },
        {
            'algorithm': 'fcfs',
            'processes': [
                {'pid': 1, 'arrival_time': 0, 'burst_time': 3, 'priority': 1},
                {'pid': 1, 'arrival_time': 1, 'burst_time': 1, 'priority': 1},
            ],
        },
        {'algorithm': 'unknown', 'processes': valid_processes()},
        {
            'algorithm': 'rr',
            'quantum': 0,
            'processes': valid_processes(),
        },
        {'algorithm': 'rr', 'processes': valid_processes()},
    ],
)
def test_schedule_rejects_invalid_input(client, payload):
    response = client.post('/api/schedule', json=payload)

    assert response.status_code == 400
    assert 'error' in response.get_json()


@pytest.mark.parametrize('endpoint', ['/api/schedule', '/api/compare'])
def test_api_rejects_more_than_100_processes(client, endpoint):
    processes = [
        {
            'pid': pid,
            'arrival_time': 0,
            'burst_time': 1,
            'priority': 1,
        }
        for pid in range(1, 102)
    ]
    response = client.post(
        endpoint,
        json={'algorithm': 'fcfs', 'processes': processes, 'quantum': 2},
    )

    assert response.status_code == 400
    assert response.get_json()['error'] == (
        'The process list cannot contain more than 100 processes.'
    )


def test_schedule_accepts_exactly_100_processes(client):
    processes = [
        {
            'pid': pid,
            'arrival_time': 0,
            'burst_time': 1,
            'priority': 1,
        }
        for pid in range(1, 101)
    ]
    response = client.post(
        '/api/schedule',
        json={'algorithm': 'fcfs', 'processes': processes},
    )

    assert response.status_code == 200
    assert len(response.get_json()['results']) == 100
