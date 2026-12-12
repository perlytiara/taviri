#!/usr/bin/python3 -I
"""Start a verified native provider host on request. Never read or return vault data."""
import plistlib
import re
import subprocess
import sys
from pathlib import Path
from xml.parsers.expat import ExpatError

HOST = "io.github.perlytiara.taviri.desktop"
TEAM_KEY = "com.apple.developer.team-identifier"
APP_KEY = "com.apple.application-identifier"
GROUP_KEY = "com.apple.security.application-groups"
CAPABILITY = "com.apple.developer.authentication-services.autofill-credential-provider"


def codesign(*args):
    return subprocess.run(
        ["/usr/bin/codesign", *args], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=8, check=True,
        env={"PATH": "/usr/bin:/bin"},
    ).stdout


def entitlements(path):
    return plistlib.loads(codesign("-d", "--entitlements", "-", "--xml", str(path)))


def verify(path, identifier, team):
    requirement = ('anchor apple generic and identifier "' + identifier +
                   '" and certificate leaf[subject.OU] = "' + team + '"')
    codesign("--verify", "--strict", "-R=" + requirement, str(path))


def verified(host):
    extension = host / "Contents/PlugIns/TaviriPasswords.appex"
    relay = host / "Contents/MacOS/TaviriPasswordRelay"
    if not extension.is_dir() or not relay.is_file():
        return "needs_provisioned_build"
    if any(path.is_symlink() for path in (host, extension, relay)):
        return "unverified"
    info = entitlements(host)
    team = info.get(TEAM_KEY, "")
    if not isinstance(team, str) or not re.fullmatch(r"[A-Z0-9]{10}", team):
        return "unverified"
    for path, suffix in [(host, ""), (extension, ".passwords"), (relay, ".relay")]:
        verify(path, HOST + suffix, team)
        values = info if path == host else entitlements(path)
        groups = values.get(GROUP_KEY)
        if not isinstance(groups, list) or team + ".io.taviri.autofill" not in groups:
            return "unverified"
        if path != relay and (
            values.get(CAPABILITY) is not True or values.get(TEAM_KEY) != team
            or values.get(APP_KEY) != team + "." + HOST + suffix
        ):
            return "unverified"
        if path == extension and values.get("com.apple.security.app-sandbox") is not True:
            return "unverified"
    return "signed_bundle"


def run(arguments):
    if arguments not in (["check"], ["request"]):
        return "invalid_request"
    if sys.platform != "darwin":
        return "mac_required"
    installs = [path for path in (Path.home() / "Applications/Taviri.app",
                                   Path("/Applications/Taviri.app")) if path.is_dir()]
    if not installs:
        return "not_installed"
    if len(installs) != 1:
        return "ambiguous_installation"
    host = installs[0]
    try:
        result = verified(host)
        if result != "signed_bundle" or arguments == ["check"]:
            return result
        # macOS retains focus in the user's app. No target, URL or credential is passed.
        subprocess.run(["/usr/bin/open", "-g", "-j", str(host)], check=True,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=8, env={"PATH": "/usr/bin:/bin"})
        return "select_field"
    except (OSError, ValueError, TypeError, AttributeError, ExpatError, plistlib.InvalidFileException,
            subprocess.SubprocessError):
        return "unavailable"


if __name__ == "__main__":
    status = run(sys.argv[1:])
    print(status)
    sys.exit(0 if status in ("signed_bundle", "select_field") else 1)
