import os
from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_dashboard(monkeypatch):
    monkeypatch.setenv("LAB_BROWSER","1")
    monkeypatch.setenv("LAB_PORT","ui-"+os.urandom(8).hex())
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=35).run()
    assert not at.exception and at.metric[0].value=="Equal weight"
    at.number_input[0].set_value(5)
    at.button[0].click().run()
    assert not at.exception and at.success[0].value=="Settings saved"
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=35).run()
    assert at.number_input[0].value==5
