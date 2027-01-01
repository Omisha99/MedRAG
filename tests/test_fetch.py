import xml.etree.ElementTree as ET

from medrag.fetch import extract_text

def test_extract_tetx_preserves_spaces():

    element = ET.fromstring(
        "<AbstractText>Cancer vaccines stimulate immune responses.</AbstractText>"
    )

    result = extract_text(element)

    assert result == "Cancer vaccines stimulate immune responses."


def test_extract_text_normalizes_whitespace():

    element = ET.fromstring(
        "<AbstractText>  Cancer   vaccines \n stimulate immunity.  </AbstractText>"
    )

    result = extract_text(element)

    assert result == "Cancer vaccines stimulate immunity."


def test_extract_text_handles_nested_tags():

    element = ET.fromstring(
        "<ArticleTitle>Expression of <i>TP53</i> in cancer cells</ArticleTitle>"
    )

    result = extract_text(element)

    assert result == "Expression of TP53 in cancer cells"


def test_extract_text_handles_missing_element():

    assert extract_text(None) == ""
