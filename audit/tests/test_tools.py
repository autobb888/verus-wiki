import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import extract  # noqa: E402
import ledger  # noqa: E402
import leakcheck  # noqa: E402

PAGE = """# Title

Prose mentioning `verus getinfo` inline is not an example.

```bash
./verus -testnet getinfo
```

```bash
# a comment
verus -chain=vrsctest sendcurrency "myid@" '[{
  "address": "bob@",
  "amount": 5
}]'
```

```bash
curl -s -u rpcuser:rpcpassword \\
  -X POST http://localhost:18843 \\
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentity","params":["myid@"]}'
```

```json
{ "result": { "name": "myid" } }
```

```bash
./verusd -testnet -fastload
verus help
```
"""


class Extract(unittest.TestCase):
    def setUp(self):
        self.ex = extract.extract(PAGE)

    def test_finds_exactly_the_examples(self):
        self.assertEqual([(e["kind"], e["command"]) for e in self.ex],
                         [("cli", "getinfo"), ("cli", "sendcurrency"), ("rpc", "getidentity"),
                          ("daemon", "verusd"), ("cli", "help")])

    def test_numbering_and_lines(self):
        self.assertEqual([e["n"] for e in self.ex], [1, 2, 3, 4, 5])
        self.assertEqual(self.ex[0]["line"], 6)
        self.assertEqual(self.ex[1]["line"], 11)

    def test_multiline_quote_is_one_example(self):
        self.assertIn('"amount": 5', self.ex[1]["raw"])
        self.assertTrue(self.ex[1]["raw"].endswith("}]'"))

    def test_unfenced_file_is_scanned_by_line(self):
        ex = extract.extract("Use this:\nverus -testnet getblockcount\nthen stop.\n")
        self.assertEqual([(e["command"], e["line"]) for e in ex], [("getblockcount", 2)])

    def test_placeholders_do_not_break_parsing(self):
        ex = extract.extract("```\nverus getaddressbalance '{\"addresses\":[\"<R-address>\"]}'\n```\n")
        self.assertEqual(ex[0]["command"], "getaddressbalance")


def ev(n, command, verdict="confirmed", **kw):
    base = {"n": n, "kind": "example", "command": command, "verdict": verdict,
            "evidence": ["E000001"], "pass": "A"}
    base.update(kw)
    return base


EXAMPLES = [{"n": 1, "line": 5, "kind": "cli", "command": "getinfo", "raw": ""},
            {"n": 2, "line": 9, "kind": "cli", "command": "getblock", "raw": ""}]
CALLS = {"E000001": "getinfo", "E000002": "getblock"}


class Ledger(unittest.TestCase):
    def test_missing_example_fails(self):
        p = ledger.problems(EXAMPLES, [ev(1, "getinfo")], calls=CALLS)
        self.assertTrue(any("example 2" in x and "no evidence line" in x for x in p))

    def test_complete_passes(self):
        lines = [ev(1, "getinfo"), ev(2, "getblock", evidence=["E000002"])]
        self.assertEqual(ledger.problems(EXAMPLES, lines, calls=CALLS), [])

    def test_confirmed_without_evidence_fails(self):
        lines = [ev(1, "getinfo", evidence=[]), ev(2, "getblock", evidence=["E000002"])]
        self.assertTrue(any("needs at least one evidence" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))

    def test_confirmed_example_must_cite_a_call_that_ran_it(self):
        lines = [ev(1, "getinfo"), ev(2, "getblock", evidence=["E000001"])]
        self.assertTrue(any("no cited wrapper call ran 'getblock'" in x
                            for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))

    def test_unknown_evidence_id_fails(self):
        lines = [ev(1, "getinfo", evidence=["E999999"]), ev(2, "getblock", evidence=["E000002"])]
        self.assertTrue(any("E999999 is not a daemon call" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))

    def test_invented_evidence_form_fails(self):
        lines = [ev(1, "getinfo", evidence=["I remember this"]), ev(2, "getblock", evidence=["E000002"])]
        self.assertTrue(any("not a recognised form" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))

    def test_norun_needs_listed_reason(self):
        lines = [ev(1, "getinfo", verdict="norun", reason="because", evidence=[]),
                 ev(2, "getblock", evidence=["E000002"])]
        self.assertTrue(any("norun reason" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))
        lines[0]["reason"] = "wildcard-rule"
        self.assertEqual(ledger.problems(EXAMPLES, lines, calls=CALLS), [])

    def test_pending_fixture_passes_until_final(self):
        lines = [ev(1, "getinfo", verdict="pending-fixture", reason="needs a sandbox identity", evidence=[]),
                 ev(2, "getblock", evidence=["E000002"])]
        self.assertEqual(ledger.problems(EXAMPLES, lines, calls=CALLS), [])
        self.assertTrue(any("still pending-fixture" in x
                            for x in ledger.problems(EXAMPLES, lines, final=True, calls=CALLS)))

    def test_shifted_numbering_is_caught(self):
        lines = [ev(1, "getblock", evidence=["E000002"]), ev(2, "getinfo")]
        self.assertTrue(any("re-run extract.py" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))

    def test_claim_lines_need_a_claim_and_source_refs_are_accepted(self):
        lines = [ev(1, "getinfo"), ev(2, "getblock", evidence=["E000002"]),
                 {"n": "c1", "kind": "claim", "claim": "Root IDs cost 100", "verdict": "confirmed",
                  "evidence": ["facts.md", "src/pbaas/reserves.h:1414", "help/getinfo.txt"], "pass": "A"}]
        self.assertEqual(ledger.problems(EXAMPLES, lines, calls=CALLS), [])
        lines[2]["claim"] = ""
        self.assertTrue(ledger.problems(EXAMPLES, lines, calls=CALLS))

    def test_flagged_needs_reason(self):
        lines = [ev(1, "getinfo"), ev(2, "getblock", evidence=["E000002"]),
                 {"n": "c1", "kind": "claim", "claim": "x", "verdict": "flagged", "evidence": [], "pass": "A"}]
        self.assertTrue(any("needs a reason" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))


    def test_not_checkable_needs_a_listed_reason(self):
        lines = [ev(1, "getinfo"), ev(2, "getblock", evidence=["E000002"]),
                 {"n": "c1", "kind": "claim", "claim": "Pool fees are about 1%", "verdict": "not-checkable",
                  "reason": "external-service", "note": "labelled as of December 2026", "evidence": [], "pass": "B"}]
        self.assertEqual(ledger.problems(EXAMPLES, lines, calls=CALLS), [])
        lines[2]["reason"] = "could not be bothered"
        self.assertTrue(any("not-checkable reason" in x for x in ledger.problems(EXAMPLES, lines, calls=CALLS)))

    def test_web_record_is_an_evidence_form(self):
        self.assertTrue(ledger.EVIDENCE_REF.match("web/github-release-v1.3.0.md"))
        self.assertFalse(ledger.EVIDENCE_REF.match("web/https://example.com"))


class LeakCheck(unittest.TestCase):
    SB = "RSandboxAddr1111111111111111111111"
    W = "RWalletAddr99999999999999999999999"
    I = "iWalletIdentity8888888888888888888"

    def leaks(self, text):
        return leakcheck.find_leaks(text, ["s3cretpassw0rd"], {self.W, self.I, self.SB}, {self.SB})

    def test_wallet_address_reported(self):
        self.assertEqual(self.leaks(f"ok\nfunds at {self.W}\n")[0][0], 2)

    def test_wallet_identity_address_reported(self):
        self.assertIn("identity i-address", self.leaks(f'getidentity "{self.I}"')[0][1])

    def test_sandbox_address_is_clean(self):
        self.assertEqual(self.leaks(f"funds at {self.SB}"), [])

    def test_live_password_reported(self):
        self.assertTrue(self.leaks("curl -u x:s3cretpassw0rd"))

    def test_generated_credential_pattern_reported(self):
        self.assertTrue(self.leaks("curl -s -u user1234567890:pass0123456789abcdef0123456789abcdef http://x"))
        self.assertEqual(self.leaks("curl -s -u rpcuser:rpcpassword http://x"), [])


if __name__ == "__main__":
    unittest.main()
