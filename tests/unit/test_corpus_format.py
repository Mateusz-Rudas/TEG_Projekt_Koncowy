"""Format korpusu: metadane i numerowane artykuły, żeby dało się cytować źródła."""

import re
from pathlib import Path

import pytest

CORPUS = sorted((Path(__file__).parents[2] / "data" / "corpus").glob("*.md"))
FIELDS = ("tytul", "wersja", "url", "pobrano", "sprawdzono_zmiany", "rodzaj")


def test_corpus_has_three_acts():
    assert len(CORPUS) == 3


@pytest.mark.parametrize("path", CORPUS, ids=lambda p: p.stem)
def test_document_format(path):
    _, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in header.splitlines())
    assert all(meta.get(field) for field in FIELDS)

    headings = re.findall(r"^## (.+)$", body, re.MULTILINE)
    assert headings and len(headings) == len(set(headings))
    assert all(h.startswith("Art. ") for h in headings)
    # Numery stron i przypisy z PDF nie mogą trafić do cytatów.
    assert "Dziennik Ustaw" not in body
    assert "w odnośniku" not in body
