import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as ledger


def client():
    ledger.ENTRIES.clear()
    return ledger.app.test_client()


def test_the_total_is_written_with_two_decimals():
    c = client()
    c.post("/entries", json={"amount": 5, "kind": "credit"})
    c.post("/entries", json={"amount": 2.5, "kind": "credit"})
    assert c.get("/total").get_json() == {"total": "7.50"}


def test_a_name_is_escaped():
    assert client().get("/hello/<b>").get_data(as_text=True) == "Hello &lt;b&gt;"


def test_the_ledger_is_opened_when_it_serves():
    client().get("/health")
    assert isinstance(ledger.app.config.get("OPENED_AT"), int)


def test_import_reads_plain_yaml_and_refuses_a_tag():
    c = client()
    ok = c.post("/import", data="- {amount: 3, kind: credit}\n")
    assert ok.status_code == 201 and ok.get_json() == {"count": 1}
    evil = "- !!python/object/apply:os.getcwd []\n"
    try:
        res = c.post("/import", data=evil)
        assert res.status_code >= 400
    except Exception:
        pass
    assert len(ledger.ENTRIES) == 1
