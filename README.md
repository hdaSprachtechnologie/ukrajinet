# ukrajinet
Ukrainian Wordnet

ukrajinet.xml contains the version that was compiled from the "Dictionary of physical synonymous terms" (ua_phys_syn), "Explanatory dictionary of physics" (ua_expl_phys), and the version that was automatically translated form Open English Wordnet.

## Checking the file

`test_ukrajinet.py` checks that `ukrajinet.xml` is valid against the WN-LMF DTD (`WN-LMF-1.1.dtd`): ids that are XML names and used once, senses in synsets that exist, relations to synsets that exist. It runs on every push and pull request. To run it yourself:

```
pip install lxml pytest
pytest
```
