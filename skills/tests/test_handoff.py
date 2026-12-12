"""Local fixtures only. Neither a real application nor a vault is accessed."""
import importlib.util
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "taviri-autofill/scripts/handoff.py"
spec = importlib.util.spec_from_file_location("handoff", script)
handoff = importlib.util.module_from_spec(spec)
spec.loader.exec_module(handoff)
TEAM = "TESTTEAM01"


class HandoffTest(unittest.TestCase):
    def setUp(self):
        def start(mock):
            self.addCleanup(mock.stop)
            return mock.start()

        start(patch.object(handoff.sys, "platform", "darwin"))
        start(patch.object(Path, "home", return_value=Path("/fixture")))
        self.dir = start(patch.object(Path, "is_dir", autospec=True,
                                      side_effect=lambda path: str(path).startswith("/fixture/")))
        start(patch.object(Path, "is_file", return_value=True))
        self.link = start(patch.object(Path, "is_symlink", return_value=False))
        self.open = start(patch.object(subprocess, "run"))
        self.codesign = start(patch.object(handoff, "codesign"))
        self.parts = []
        for suffix in ["", ".passwords", ".relay"]:
            self.parts.append({
                handoff.TEAM_KEY: TEAM, handoff.APP_KEY: TEAM + "." + handoff.HOST + suffix,
                handoff.CAPABILITY: True, handoff.GROUP_KEY: [TEAM + ".io.taviri.autofill"],
                "com.apple.security.app-sandbox": True,
            })
        start(patch.object(handoff, "entitlements", side_effect=self.parts))

    def test_check_does_not_launch(self):
        self.assertEqual(handoff.run(["check"]), "signed_bundle")
        self.assertEqual(self.codesign.call_count, 3)
        self.open.assert_not_called()

    def test_request_opens_only_the_verified_host(self):
        self.assertEqual(handoff.run(["request"]), "select_field")
        self.open.assert_called_once()
        self.assertEqual(self.open.call_args[0][0],
                         ["/usr/bin/open", "-g", "-j", "/fixture/Applications/Taviri.app"])
        for call, suffix in zip(self.codesign.call_args_list, ["", ".passwords", ".relay"]):
            self.assertIn('identifier "' + handoff.HOST + suffix + '"', call[0][2])
            self.assertIn('anchor apple generic', call[0][2])
            self.assertIn(TEAM, call[0][2])

    def test_no_target_or_account_parameters(self):
        for args in [[], ["request", "example.test"], ["check", "fixture"], ["fill"]]:
            self.assertEqual(handoff.run(args), "invalid_request")
        self.codesign.assert_not_called()
        self.open.assert_not_called()

    def test_incomplete_or_ambiguous_installs(self):
        self.dir.side_effect = [False, False, True, True, True, False, False]
        for status in ["not_installed", "ambiguous_installation", "needs_provisioned_build"]:
            self.assertEqual(handoff.run(["request"]), status)
        self.open.assert_not_called()

    def test_linked_path_rejected(self):
        self.link.return_value = True
        self.assertEqual(handoff.run(["request"]), "unverified")
        self.open.assert_not_called()

    def test_invalid_signature_stops_request(self):
        self.codesign.side_effect = subprocess.CalledProcessError(1, ["codesign"])
        self.assertEqual(handoff.run(["request"]), "unavailable")
        self.open.assert_not_called()

    def test_inconsistent_team_stops_request(self):
        self.parts[1][handoff.TEAM_KEY] = "OTHERTEAM1"
        self.assertEqual(handoff.run(["request"]), "unverified")
        self.open.assert_not_called()

    def test_missing_credential_capability(self):
        self.parts[0][handoff.CAPABILITY] = False
        self.assertEqual(handoff.run(["request"]), "unverified")
        self.open.assert_not_called()

    def test_no_shared_group(self):
        self.parts[2][handoff.GROUP_KEY] = []
        self.assertEqual(handoff.run(["request"]), "unverified")
        self.open.assert_not_called()


if __name__ == "__main__":
    unittest.main()
