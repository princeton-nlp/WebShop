import json
from itertools import combinations
from pathlib import Path
from runpy import run_path
from unittest.mock import Mock, patch

import pytest


@pytest.fixture
def get_data(monkeypatch):
    monkeypatch.chdir(Path(__file__).resolve().parents[2] / 'baseline_models')
    # Load the script without installing datasets or downloading BART.
    with patch.dict('sys.modules', {
        'datasets': Mock(),
        'transformers': Mock(),
        'transformers.models.bart.modeling_bart': Mock(),
    }):
        return run_path('train_search_il.py')['get_data']


def test_search_splits(get_data):
    splits = {}
    for split, count in [('train', 1421), ('validation', 68), ('test', 708)]:
        goals, searches = get_data(split)
        assert len(goals) == len(searches) == count
        assert all(goal == goal.strip() for goal in goals)
        splits[split] = set(goals)

    for left, right in combinations(splits.values(), 2):
        assert left.isdisjoint(right)


def test_search_split_boundaries(get_data, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = tmp_path / 'data'
    data.mkdir()
    goals = ['unused'] * 1502
    goals[499:501] = ['test ', 'first validation']
    goals[1499:] = ['last validation', 'train ', 'first validation']
    queries = {
        'test ': ['test'],
        'first validation': ['one'],
        'last validation': ['two'],
        'train ': ['a', 'b'],
    }
    (data / 'human_goals.json').write_text(json.dumps(goals))
    (data / 'goal_query_map.json').write_text(json.dumps(queries))

    assert get_data('test') == (['test'], ['test'])
    assert get_data('validation') == (['first validation', 'last validation'], ['one', 'two'])
    assert get_data('train') == (['train', 'train'], ['a', 'b'])
