"""Test Liquid template syntax in _includes/*.html files."""

import os
import re
import glob

import pytest


root_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..")
includes_dir = os.path.join(root_dir, "_includes")

# Collect all .html files in _includes/
template_files = glob.glob(os.path.join(includes_dir, "*.html"))


@pytest.mark.parametrize("filepath", template_files, ids=lambda p: os.path.relpath(p, root_dir))
def test_no_double_brace_percent_tags(filepath):
    """Check that no template uses '{{% ... %}}' instead of '{% ... %}'.

    '{{%' is not valid Liquid syntax — it should be '{%'.
    This catches typos where an extra '{' is prepended to a tag block.
    """
    with open(filepath) as f:
        content = f.read()

    # Match {{% (possibly with whitespace between {{ and %)
    bad_tags = re.findall(r'\{\{\s*%', content)
    assert not bad_tags, (
        f"Found {len(bad_tags)} invalid '{{{{% ... %}}}}' tag(s) in {filepath}. "
        f"Use '{{% ... %}}' instead (single brace + percent)."
    )


@pytest.mark.parametrize("filepath", template_files, ids=lambda p: os.path.relpath(p, root_dir))
def test_no_percent_double_brace_end_tags(filepath):
    """Check that no template uses '{{% ... %}}' closing syntax.

    '%}}' is not valid Liquid — it should be '%}'.
    """
    with open(filepath) as f:
        content = f.read()

    bad_tags = re.findall(r'%\s*\}\}', content)
    assert not bad_tags, (
        f"Found {len(bad_tags)} invalid closing '%}}}}' in {filepath}. "
        f"Use '%}}' instead."
    )


@pytest.mark.parametrize("filepath", template_files, ids=lambda p: os.path.relpath(p, root_dir))
def test_no_nested_braces_in_tags(filepath):
    """Check that '{%' tags don't contain nested '{{' output expressions.

    e.g. '{% if {{include.foo}} %}' is invalid — should be '{% if include.foo %}'.
    """
    with open(filepath) as f:
        content = f.read()

    # Find {% ... {{ ... }} ... %} patterns (nested {{ inside {% %})
    bad_tags = re.findall(r'\{%[^%]*\{\{[^}]*\}\}[^%]*%\}', content)
    assert not bad_tags, (
        f"Found {len(bad_tags)} tag(s) with nested '{{{{ }}}}' inside '{{% %}}' in {filepath}. "
        f"Remove the inner double braces."
    )


@pytest.mark.parametrize("filepath", template_files, ids=lambda p: os.path.relpath(p, root_dir))
def test_balanced_if_endif(filepath):
    """Check that {% if %} and {% endif %} are balanced in each template."""
    with open(filepath) as f:
        content = f.read()

    # Count only valid Liquid tags (not the broken {{% ones)
    if_tags = re.findall(r'\{%-?\s*if\s', content)
    endif_tags = re.findall(r'\{%-?\s*endif\s*-?%\}', content)
    elsif_tags = re.findall(r'\{%-?\s*elsif\s', content)
    else_tags = re.findall(r'\{%-?\s*else\s*-?%\}', content)

    assert len(if_tags) == len(endif_tags), (
        f"Unbalanced if/endif in {filepath}: "
        f"found {len(if_tags)} {{% if %}} but {len(endif_tags)} {{% endif %}}."
    )
