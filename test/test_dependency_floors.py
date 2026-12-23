"""The dependency floors exclude the releases that this package cannot use."""
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement

PYPROJECT = Path(__file__).parents[1] / "pyproject.toml"


def _declared():
    lines = tomllib.loads(PYPROJECT.read_text())["project"]["dependencies"]
    return {r.name: r.specifier for r in map(Requirement, lines)}


@pytest.mark.parametrize("name, release", [
    # imports ContentType and GENRE_NEWS, which no mediavocab from 1.0 has together
    ("tutubo", "4.3.0a1"),
    # has no ClassificationResult, which tutubo 4.3.1a1 imports
    ("mediavocab", "1.0.1a1"),
    # sends requests that YouTube Music refuses
    ("ytmusicapi", "0.22.0"),
])
def test_the_floor_excludes_a_release_that_does_not_work(name, release):
    assert not _declared()[name].contains(release, prereleases=True)


def test_ovos_utils_is_declared():
    # the package imports ovos_utils.log
    assert "ovos-utils" in _declared()
