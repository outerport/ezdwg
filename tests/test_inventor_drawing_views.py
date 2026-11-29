"""An Autodesk Inventor DWG places each drawing view as an ACIDBLOCKREFERENCE, an INSERT with fields of its own
appended, and opens on its paper layout."""

from __future__ import annotations

from pathlib import Path

import ezdwg
from ezdwg import raw

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = str(ROOT / "test_dwg/croningp/motor_and_magnet.dwg")


def test_each_drawing_view_is_read_as_an_insert_of_its_block() -> None:
    document = ezdwg.read(SAMPLE)
    model = {int(row.handle): row.dxf["name"] for row in document.modelspace().query("INSERT")}
    paper = [row.dxf["name"] for row in document.paperspace().query("INSERT")]
    assert len(model) == 11
    assert model[507] == "*I5"
    assert len(paper) == 16
    assert all(name.startswith("*I") for name in [*model.values(), *paper])


def test_a_model_space_view_names_the_viewport_that_shows_it() -> None:
    types = {row[0]: row[4] for row in raw.list_object_headers_with_type(SAMPLE)}
    references = dict(raw.decode_object_handle_stream_refs(SAMPLE, [507]))
    assert [types[handle] for handle in references[507]] == ["LAYER", "BLOCK_HEADER", "VIEWPORT"]


def test_tilemode_says_which_tab_the_drawing_opens_on() -> None:
    assert ezdwg.read(SAMPLE).header_variables()["tilemode"] is False
    assert ezdwg.read(str(ROOT / "examples/data/line_2000.dwg")).header_variables()["tilemode"] is True
