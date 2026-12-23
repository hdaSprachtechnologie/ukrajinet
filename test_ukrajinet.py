"""Checks that ukrajinet.xml is valid WN-LMF.

Run with ``pytest`` (needs lxml).  The DTD is read from the copy in this
repository, so no network is needed.
"""
from pathlib import Path

from lxml import etree

HERE = Path(__file__).parent
WORDNET = HERE / 'ukrajinet.xml'
DTD = HERE / 'WN-LMF-1.1.dtd'


class LocalDtd(etree.Resolver):
    """Gives the parser this repository's copy of the DTD the file names."""

    def resolve(self, url, public_id, context):
        if url and url.endswith(DTD.name):
            return self.resolve_filename(str(DTD), context)
        return None


def dtd_errors(path: Path) -> list[str]:
    """What the DTD has against a file: ids that are not XML names or are
    used twice, references to ids that do not exist, elements and attributes
    the DTD does not allow.

    Args:
        path: The WN-LMF file.

    Returns:
        One message for each error, with its line; empty if the file is valid.
    """
    parser = etree.XMLParser(dtd_validation=True, no_network=True)
    parser.resolvers.add(LocalDtd())
    try:
        etree.parse(str(path), parser)
    except etree.XMLSyntaxError:
        pass   # the errors are in the log
    return [f'line {error.line}: {error.message}' for error in parser.error_log]


def test_ukrajinet_is_valid_against_the_dtd():
    errors = dtd_errors(WORDNET)
    assert not errors, f'{len(errors)} errors, the first are:\n' + '\n'.join(errors[:40])


LEXICON = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE LexicalResource SYSTEM "http://globalwordnet.github.io/schemas/WN-LMF-1.1.dtd">
<LexicalResource xmlns:dc="https://globalwordnet.github.io/schemas/dc/">
 <Lexicon id="wnuk" label="test" language="uk" email="a@example.org"
          license="https://creativecommons.org/licenses/by-sa/4.0/" version="0">
  <LexicalEntry id="{entry}">
   <Lemma partOfSpeech="n" writtenForm="край передній"/>
   <Sense id="{sense}" synset="{synset}"/>
  </LexicalEntry>
  <Synset id="wnuk-1-n" ili="" partOfSpeech="n"/>
 </Lexicon>
</LexicalResource>
'''


def check(tmp_path, entry='wnuk-край_передній-z', sense='wnuk-край_передній-z-1-n', synset='wnuk-1-n'):
    path = tmp_path / 'test.xml'
    path.write_text(LEXICON.format(entry=entry, sense=sense, synset=synset), encoding='utf-8')
    return dtd_errors(path)


def test_the_check_accepts_a_valid_file(tmp_path):
    assert check(tmp_path) == []


def test_the_check_finds_an_id_that_is_not_an_xml_name(tmp_path):
    assert check(tmp_path, sense='wnuk-край передній-z-1-n')
    assert check(tmp_path, entry="wnuk-пов'язаність-z")
    assert check(tmp_path, entry='wnuk-спирт_95%-z')


def test_the_check_finds_a_sense_in_a_synset_that_does_not_exist(tmp_path):
    assert check(tmp_path, synset='wnuk-1-a')
