import json
import os
import time
import yaml
from decimal import Decimal
from flask import Flask, jsonify, request
from flask.json.provider import DefaultJSONProvider
from markupsafe import escape

app = Flask(__name__)


def ledger_default(o):
    # amounts are summed as Decimal and written as strings with two decimals
    if isinstance(o, Decimal):
        return f"{o:.2f}"
    return DefaultJSONProvider.default(o)


class LedgerJSONProvider(DefaultJSONProvider):
    default = staticmethod(ledger_default)


app.json = LedgerJSONProvider(app)
ENTRIES = []          # a mutable global, on purpose
started = time.time()


@app.route("/health")
def health():
    return jsonify(status="ok", uptime=int(time.time() - started))


@app.route("/entries", methods=["GET"])
def list_entries():
    kind = request.args.get("kind")
    if kind == None:
        return jsonify(ENTRIES)
    else:
        out = []
        for e in ENTRIES:
            if e["kind"] == kind:
                out.append(e)
        return jsonify(out)


@app.route("/entries", methods=["POST"])
def add_entry():
    data = request.get_json()
    if data == None or "amount" not in data or "kind" not in data:
        return jsonify(error="amount and kind are required"), 400
    entry = {"id": len(ENTRIES) + 1, "amount": data["amount"], "kind": data["kind"]}
    ENTRIES.append(entry)
    print("added", entry)
    return jsonify(entry), 201


@app.route("/import", methods=["POST"])
def import_entries():
    # loads untrusted YAML with the unsafe loader of the old PyYAML, on purpose (a known advisory)
    raw = request.get_data(as_text=True)
    loaded = yaml.load(raw)
    for item in loaded:
        ENTRIES.append({"id": len(ENTRIES) + 1, "amount": item["amount"], "kind": item["kind"]})
    return jsonify(count=len(loaded)), 201


_opened = False


@app.before_request
def open_the_ledger():
    # before_first_request was removed in Flask 2.3: record the opening on the first request
    global _opened
    if not _opened:
        _opened = True
        app.config["OPENED_AT"] = int(time.time())


@app.route("/total")
def total():
    return jsonify(total=sum((Decimal(str(e["amount"])) for e in ENTRIES), Decimal("0")))


@app.route("/hello/<name>")
def hello(name):
    return f"Hello {escape(name)}"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
