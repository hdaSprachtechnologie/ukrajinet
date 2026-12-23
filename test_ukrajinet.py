"""Checks that ukrajinet.xml is valid WN-LMF.

Two checks, because neither finds everything:

* ``wn validate`` (the validator of the ``wn`` library) must report no
  error: no id used twice, no sense in a synset that does not exist, no
  relation to a synset that does not exist.  Its warnings (empty synsets,
  repeated ILIs, missing reverse relations, ...) do not fail the test; see
  them with ``python -m wn validate ukrajinet.xml``.
* The file must be valid against the DTD.  ``wn`` does not look at the
  form of an id, and an id has to be an XML name (no space, apostrophe,
  comma, ...).  The DTD is read from the copy in this repository, so no
  network is needed.

Run with ``pytest`` (needs wn and lxml).
"""
from pathlib import Path

import wn.lmf
import wn.validate
from lxml import etree

HERE = Path(__file__).parent
WORDNET = HERE / 'ukrajinet.xml'
DTD = HERE / 'WN-LMF-1.4.dtd'   # the version the DOCTYPE of ukrajinet.xml names


def wn_errors(path: Path) -> dict[str, dict]:
    """The errors (not the warnings) of ``wn validate`` for a file.

    Args:
        path: The WN-LMF file.

    Returns:
        For each check that failed, as ``code: message``, the items it
        names; empty if there is no error.
    """
    failed = {}
    for lexicon in wn.lmf.load(path, progress_handler=None)['lexicons']:
        report = wn.validate.validate(lexicon, select=('E',), progress_handler=None)
        for code, check in report.items():
            if check['items']:
                failed[f'{code}: {check["message"]}'] = check['items']
    return failed


class LocalDtd(etree.Resolver):
    """Gives the parser this repository's copy of the DTD the file names."""

    def resolve(self, url, public_id, context):
        if url and url.endswith(DTD.name):
            return self.resolve_filename(str(DTD), context)
        return None


def dtd_errors(path: Path) -> list[str]:
    """What the DTD has against a file.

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


def test_wn_validate_reports_no_error():
    failed = wn_errors(WORDNET)
    assert not failed, '\n'.join(f'{check}: {len(items)}, e.g. {list(items.items())[:5]}'
                                 for check, items in failed.items())


def test_ukrajinet_is_valid_against_the_dtd():
    with open(WORDNET, encoding='utf-8') as lines:
        assert DTD.name in next(line for line in lines if line.startswith('<!DOCTYPE'))
    errors = dtd_errors(WORDNET)
    assert not errors, f'{len(errors)} errors, the first are:\n' + '\n'.join(errors[:40])


LEXICON = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE LexicalResource SYSTEM "https://globalwordnet.github.io/schemas/WN-LMF-1.4.dtd">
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


def lexicon(tmp_path, entry='wnuk-край_передній-z', sense='wnuk-край_передній-z-1-n', synset='wnuk-1-n'):
    path = tmp_path / 'test.xml'
    path.write_text(LEXICON.format(entry=entry, sense=sense, synset=synset), encoding='utf-8')
    return path


def test_the_checks_accept_a_valid_file(tmp_path):
    assert wn_errors(lexicon(tmp_path)) == {}
    assert dtd_errors(lexicon(tmp_path)) == []


def test_the_dtd_finds_an_id_that_is_not_an_xml_name(tmp_path):
    assert dtd_errors(lexicon(tmp_path, sense='wnuk-край передній-z-1-n'))
    assert dtd_errors(lexicon(tmp_path, entry="wnuk-пов'язаність-z"))
    assert dtd_errors(lexicon(tmp_path, entry='wnuk-спирт_95%-z'))


def test_wn_validate_finds_a_sense_in_a_synset_that_does_not_exist(tmp_path):
    assert list(wn_errors(lexicon(tmp_path, synset='wnuk-1-a'))) == ['E204: synset of sense is missing']
