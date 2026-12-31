from itertools import combinations
from pathlib import Path
from unittest.mock import Mock, patch


def test_search_splits(monkeypatch):
    # Exercise the checked-in data without installing datasets or downloading BART.
    with patch.dict('sys.modules', {
        'datasets': Mock(),
        'transformers': Mock(),
        'transformers.models.bart.modeling_bart': Mock(),
    }):
        from baseline_models.train_search_il import get_data

    monkeypatch.chdir(Path(__file__).resolve().parents[2] / 'baseline_models')
    splits = {}
    for split, count in [('train', 1421), ('validation', 68), ('test', 708)]:
        goals, searches = get_data(split)
        assert len(goals) == len(searches) == count
        assert all(goal == goal.strip() for goal in goals)
        splits[split] = set(goals)

    for left, right in combinations(splits.values(), 2):
        assert left.isdisjoint(right)
