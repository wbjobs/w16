"""Test that Liquid tags in include files are well formed."""

import os
import re
import pytest

root_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..")
includes_dir = os.path.join(root_dir, "_includes")

include_files = [f for f in os.listdir(includes_dir) if f.endswith(".html")]


@pytest.mark.parametrize("filename", include_files)
def test_no_malformed_liquid_tags(filename):
    """Check that include files have no malformed Liquid delimiters.

    Writing '{{% ... %}}' (object braces wrapped around a tag) instead of
    '{% ... %}' breaks if/endif pairing and dumps the raw tag text onto
    the rendered page. This regressed _includes/_person.html.
    """
    with open(os.path.join(includes_dir, filename)) as f:
        content = f.read()

    bad = re.findall(r"\{\{%|%\}\}", content)
    assert not bad, (
        filename + " contains malformed Liquid delimiters " + str(bad)
        + r"; use '{% ... %}' not '{{% ... %}}'"
    )
