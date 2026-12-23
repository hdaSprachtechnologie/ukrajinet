# ukrajinet
Ukrainian Wordnet

ukrajinet.xml contains the version that was compiled from the "Dictionary of physical synonymous terms" (ua_phys_syn), "Explanatory dictionary of physics" (ua_expl_phys), and the version that was automatically translated form Open English Wordnet.

## Checking the file

`test_ukrajinet.py` checks that `ukrajinet.xml` is valid WN-LMF. It runs on every push and pull request. It fails if

- `wn validate` (the validator of the [wn](https://github.com/goodmami/wn) library) reports an error: an id used twice, a sense in a synset that does not exist, a relation to a synset that does not exist;
- the file is not valid against the DTD (`WN-LMF-1.4.dtd`, the version of WN-LMF the file declares), which is what finds an id that is not an XML name (one with a space, an apostrophe, a comma, ...).

To run it yourself:

```
pip install wn lxml pytest
pytest
```

`python -m wn validate ukrajinet.xml` also lists warnings, which do not fail the test: synsets with no words, ILIs used by more than one synset, repeated definitions, missing reverse relations.
