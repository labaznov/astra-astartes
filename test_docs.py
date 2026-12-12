import unittest, tempfile, pathlib, shutil

# Spec 7. A broken bundle must be detected for each handoff rule.
class Bundle(unittest.TestCase):
    def probe(self, name, old, new):
        from checkdocs import check
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)/'docs'
            shutil.copytree('docs', root)
            path = root / name
            path.write_text(path.read_text(encoding="utf8").replace(old,new), encoding="utf8")
            self.assertRaises(ValueError, check, root)
    def test_header(self): self.probe('systems/overview.md','---','+++')
    def test_kind(self): self.probe('systems/overview.md','System','X')
    def test_time(self): self.probe('systems/overview.md','+03:00','')
    def test_links(self): self.probe('index.md','systems/index','bogus/index')
    def test_index(self): self.probe('systems/index.md','[Production](overview.md)','')
    def test_log(self): self.probe('log.md','12-12','12-89')
    def test_notes(self): self.probe('systems/overview.md','[^brief]','[^missing]')
    def test_version(self): self.probe('index.md','0.2','0.9')
    def test_current(self):
        from checkdocs import check
        self.assertIsNone(check(pathlib.Path("docs")))
