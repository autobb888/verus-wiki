import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
sys.path.insert(0, AUDIT)

import rules  # noqa: E402

with open(os.path.join(AUDIT, "policy.json")) as f:
    POLICY = json.load(f)

SB = "RSandboxAddr1111111111111111111111"
SB2 = "RSandboxAddr2222222222222222222222"
FOREIGN = "RForeignAddr9999999999999999999999"
SANDBOX = {SB, SB2}


class FakeChain:
    ids = {"mine@": [SB], "old@": [FOREIGN], "mixed@": [SB, FOREIGN], "sub.mine@": [SB2]}
    txs = {"aa": [SB], "bb": [SB, FOREIGN], "cc": []}

    def identity_addresses(self, name, parent=None):
        if parent:
            name = name.rstrip("@") + "." + parent
        return self.ids.get(name)

    def tx_input_addresses(self, hexstr):
        return self.txs[hexstr]


def check(argv, net="testnet"):
    return rules.check(net, argv, POLICY, SANDBOX, FakeChain())


class Basics(unittest.TestCase):
    def test_read_allowed_on_testnet(self):
        self.assertIsNone(check(["getinfo"]))

    def test_wallet_command_refused_on_mainnet(self):
        self.assertIsNotNone(check(["getwalletinfo"], net="mainnet"))

    def test_chain_read_allowed_on_mainnet(self):
        self.assertIsNone(check(["getcurrency", "VRSC"], net="mainnet"))

    def test_spend_refused_on_mainnet(self):
        self.assertIsNotNone(check(["sendcurrency", SB, "[]"], net="mainnet"))

    def test_unclassified_command_refused(self):
        self.assertIn("not in audit/policy.json", check(["frobnicate"]))

    def test_client_option_refused(self):
        self.assertIsNotNone(check(["-rpcport=1", "getinfo"]))

    def test_every_never_command_refused(self):
        for cmd in POLICY["never"]:
            self.assertIsNotNone(check([cmd, SB, "1"]), cmd)
        for cmd in ("stop", "dumpprivkey", "invalidateblock", "sendtoaddress", "sendmany", "sendfrom"):
            self.assertIn(cmd, POLICY["never"])


class Wildcards(unittest.TestCase):
    def test_bare_wildcards(self):
        for w in ("*", "R*", "i*"):
            self.assertIn("wildcard", check(["sendcurrency", w, "[]"]), w)

    def test_wildcard_refused_even_for_read_commands(self):
        self.assertIn("wildcard", check(["getbalance", "*"]))

    def test_wildcard_inside_json(self):
        self.assertIn("wildcard", check(["sendcurrency", SB, '[{"address":"*","amount":1}]']))
        self.assertIn("wildcard", check(["z_mergetoaddress", '["ANY_TADDR"]', "zs1x"]))

    def test_wildcard_refused_on_mainnet_too(self):
        self.assertIn("wildcard", check(["getcurrency", "*"], net="mainnet"))


class FundingSource(unittest.TestCase):
    def test_commitment_without_source_refused(self):
        r = check(["registernamecommitment", "alice", SB])
        self.assertIn("funding source", r)

    def test_commitment_with_sandbox_source_allowed(self):
        self.assertIsNone(check(["registernamecommitment", "alice", SB, "", "", SB]))

    def test_commitment_with_foreign_source_refused(self):
        self.assertIsNotNone(check(["registernamecommitment", "alice", SB, "", "", FOREIGN]))

    def test_commitment_with_foreign_control_address_refused(self):
        self.assertIsNotNone(check(["registernamecommitment", "alice", FOREIGN, "", "", SB]))

    def test_registeridentity_without_source_refused(self):
        reg = json.dumps({"txid": "t", "identity": {"name": "alice", "primaryaddresses": [SB]}})
        self.assertIn("funding source", check(["registeridentity", reg]))
        self.assertIsNone(check(["registeridentity", reg, "false", "80", SB]))

    def test_registeridentity_foreign_primary_refused(self):
        reg = json.dumps({"txid": "t", "identity": {"name": "alice", "primaryaddresses": [FOREIGN]}})
        self.assertIn("primary address", check(["registeridentity", reg, "false", "80", SB]))


class ExistingIdentities(unittest.TestCase):
    def upd(self, name, **extra):
        return ["updateidentity", json.dumps({"name": name, **extra}), "false", "false", "0.0001", SB]

    def test_update_foreign_identity_refused(self):
        self.assertIn("not a sandbox identity", check(self.upd("old")))

    def test_update_partly_foreign_identity_refused(self):
        self.assertIn("not a sandbox identity", check(self.upd("mixed")))

    def test_update_unknown_identity_refused(self):
        self.assertIn("not a sandbox identity", check(self.upd("nosuch")))

    def test_update_sandbox_identity_allowed(self):
        self.assertIsNone(check(self.upd("mine")))

    def test_update_sandbox_subidentity_allowed(self):
        self.assertIsNone(check(self.upd("sub", parent="mine@")))

    def test_update_without_source_refused(self):
        self.assertIn("funding source", check(["updateidentity", json.dumps({"name": "mine"})]))

    def test_revoke_foreign_identity_refused(self):
        self.assertIsNotNone(check(["revokeidentity", "old@", "false", "false", "0.0001", SB]))
        self.assertIsNone(check(["revokeidentity", "mine@", "false", "false", "0.0001", SB]))

    def test_sendcurrency_from_identity(self):
        self.assertIsNone(check(["sendcurrency", "mine@", "[]"]))
        self.assertIsNotNone(check(["sendcurrency", "old@", "[]"]))
        self.assertIsNotNone(check(["sendcurrency", FOREIGN, "[]"]))

    def test_offer_of_foreign_identity_refused(self):
        offer = json.dumps({"changeaddress": SB, "offer": {"identity": "old@"}, "for": {"currency": "vrsctest", "amount": 1}})
        self.assertIn("offer.identity", check(["makeoffer", SB, offer]))

    def test_definecurrency_on_foreign_identity_refused(self):
        self.assertIsNotNone(check(["definecurrency", json.dumps({"name": "old", "options": 32})]))
        self.assertIsNone(check(["definecurrency", json.dumps({"name": "mine", "options": 32})]))

    def test_signing_with_foreign_identity_refused(self):
        self.assertIsNotNone(check(["signmessage", "old@", "hi"]))
        self.assertIsNotNone(check(["signdata", json.dumps({"address": "old@", "message": "hi"})]))
        self.assertIsNone(check(["signdata", json.dumps({"address": "mine@", "message": "hi"})]))


class RawTransactions(unittest.TestCase):
    def test_all_sandbox_inputs_allowed(self):
        self.assertIsNone(check(["sendrawtransaction", "aa"]))

    def test_foreign_input_refused(self):
        self.assertIn("input from", check(["sendrawtransaction", "bb"]))

    def test_no_checkable_inputs_refused(self):
        self.assertIsNotNone(check(["sendrawtransaction", "cc"]))

    def test_unresolvable_refused(self):
        self.assertIn("could not resolve", check(["sendrawtransaction", "zz"]))


class Misc(unittest.TestCase):
    def test_operation_result_needs_ids(self):
        self.assertIsNotNone(check(["z_getoperationresult"]))
        self.assertIsNotNone(check(["z_getoperationresult", "[]"]))
        self.assertIsNone(check(["z_getoperationresult", '["opid-1"]']))

    def test_converter_amount_search_needs_slippage(self):
        # E001112 (2026-12-11): this form never returned and froze the node.
        hang = '{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}'
        self.assertIn("slippage", check(["getcurrencyconverters", hang]))
        self.assertIn("slippage", rules.check("mainnet", ["getcurrencyconverters", hang], POLICY, SANDBOX, FakeChain()))
        zero = '{"convertto":"USD","fromcurrency":"VRSCTEST","amount":10,"slippage":0}'
        self.assertIn("slippage", check(["getcurrencyconverters", zero]))
        ok = '{"convertto":"USD","fromcurrency":"VRSCTEST","amount":10,"slippage":0.01}'
        self.assertIsNone(check(["getcurrencyconverters", ok]))
        self.assertIsNone(check(["getcurrencyconverters", "VRSCTEST", "USD"]))
        self.assertIsNone(check(["getcurrencyconverters", '{"convertto":"USD","fromcurrency":"VRSCTEST"}']))

    def test_merge_needs_sandbox_sources(self):
        self.assertIsNone(check(["z_mergetoaddress", json.dumps([SB]), "zs1x"]))
        self.assertIsNotNone(check(["z_mergetoaddress", json.dumps([SB, FOREIGN]), "zs1x"]))


class PolicyCoverage(unittest.TestCase):
    def test_every_daemon_command_is_in_exactly_one_class(self):
        path = os.path.join(AUDIT, "truth", "commands.txt")
        if not os.path.exists(path):
            self.skipTest("audit/truth/commands.txt not captured yet")
        with open(path) as f:
            commands = [line.strip() for line in f if line.strip()]
        self.assertEqual(len(commands), 200)
        for cmd in commands:
            n = sum(cmd in POLICY[k] for k in ("read", "create", "never", "gated"))
            self.assertEqual(n, 1, f"{cmd} is in {n} policy classes")
        known = set(commands)
        for k in ("read", "create", "never", "gated", "mainnet_read", "wallet_wide"):
            for cmd in POLICY[k]:
                self.assertIn(cmd, known, f"{cmd} in policy {k} is not a 1.3.0 command")


if __name__ == "__main__":
    unittest.main()
