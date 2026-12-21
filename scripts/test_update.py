"""Offline release selection, verification and formula tests."""
from hashlib import sha256
from pathlib import Path
import unittest

import update


def release(version, data=b"example"):
    name = update.archive(version)
    sidecar = (sha256(data).hexdigest() + "  " + name + "\n").encode()
    assets = [
        {"name": key, "digest": "sha256:" + sha256(value).hexdigest(), "state": "uploaded"}
        for key, value in ((name, data), (name + ".sha256", sidecar))
    ]
    return {"tag_name": "v" + version, "draft": False, "prerelease": "-" in version, "assets": assets}


class TestUpdate(unittest.TestCase):
    def setUp(self):
        self.formula = Path("Formula/computwin.rb").read_text()
        self.current = update.parse(self.formula)
        self.before = update.render(self.formula, *self.current)
        self.digest = "a" * 64

    def test_numeric_order(self):
        versions = ["1.0.0-preview.9", "1.0.0-preview.10", "1.0.0", "1.0.1-preview.1"]
        self.assertEqual(sorted(reversed(versions), key=update.order), versions)
        items = [release(v) for v in versions]
        items[-1]["draft"] = True
        items.append({"tag_name": "docs", "draft": False})
        self.assertEqual(update.latest(items)["tag_name"], "v1.0.0")

    def test_invalid_versions(self):
        for name in ("v1.2.3", "01.0.0", "1.2.3-preview.01", "1.0.0-rc.1", "1.2.3\n", "../tag"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                update.order(name)

    def test_checksum(self):
        version = "1.0.1-preview.2"
        item = release(version)
        digest = sha256(b"example").hexdigest()
        sidecar = (digest + "  " + update.archive(version) + "\n").encode()
        self.assertEqual(update.verify(item, b"example", sidecar), digest)
        for binary, line in [(b"wrong", sidecar), (b"example", b"wrong")]:
            with self.assertRaises(ValueError):
                update.verify(item, binary, line)
        other = (digest + "  wrong.tar.gz\n").encode()
        item["assets"][1]["digest"] = "sha256:" + sha256(other).hexdigest()
        with self.assertRaises(ValueError):
            update.verify(item, b"example", other)

    def test_incomplete_release_fails(self):
        item = release("1.0.0")
        item["assets"].pop()
        with self.assertRaises(ValueError):
            update.verify(item, b"example", b"")
        item = release("1.0.0")
        item["assets"][0]["state"] = "starter"
        with self.assertRaises(ValueError):
            update.verify(item, b"example", b"")

    def test_tested_formula_must_match_the_release_author_and_all_bytes(self):
        item = release(self.current[0])
        self.assertFalse(update.already_tested(item, self.formula))
        digest = sha256(self.formula.encode()).hexdigest()
        item["body"] = f"Notes\n\n<!-- homebrew-formula-sha256: {digest} -->"
        item["author"] = {"login": "other-user"}
        self.assertFalse(update.already_tested(item, self.formula))
        item["author"] = {"login": "github-actions[bot]"}
        self.assertTrue(update.already_tested(item, self.formula))
        self.assertFalse(update.already_tested(item, self.formula + "# changed\n"))

    def test_only_three_lines_change_and_no_rewrite(self):
        self.assertEqual(self.before, self.formula)
        version = "99999.0.0-preview.2"
        after = update.render(self.formula, version, self.digest)
        self.assertEqual(update.parse(after), (version, self.digest))
        self.assertEqual(sum(x != y for x, y in zip(self.formula.splitlines(), after.splitlines())), 3)
        self.assertEqual(after.split("  license ")[1], self.formula.split("  license ")[1])
        with self.assertRaises(ValueError):
            update.render(after, *self.current)
        with self.assertRaises(ValueError):
            update.render(after, version, "b" * 64)
        with self.assertRaises(ValueError):
            update.render(self.formula, version, "abc")
        with self.assertRaises(ValueError):
            update.parse(self.formula.replace("github.com/", "example.org/"))


if __name__ == "__main__":
    unittest.main()
