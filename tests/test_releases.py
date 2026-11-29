import json
import tempfile
import unittest
from pathlib import Path

from scripts import update_releases as index


def catalog(*items):
    return index.encode({"games": [
        {"id": name, "projects": [{"id": project, "source": {
            "provider": "github", "github_repository": repo}} for project, repo in projects]}
        for name, projects in items]})


class Source:
    def __init__(self, values):
        self.values = values
        self.calls = []

    def paginate(self, url):
        repo = url.split("/repos/")[1].removesuffix("/releases")
        self.calls.append(repo)
        result = self.values[repo]
        if isinstance(result, Exception):
            raise result
        return result


def releases(repo, numbers):
    return [
        {"tag_name": f"v{n}", "published_at": f"2026-11-{n:02}T00:00:00Z",
         "prerelease": n == 12, "html_url": f"https://github.com/{repo}/releases/tag/v{n}",
         "assets": [{"name": "win.zip", "size": 193, "state": "uploaded",
                     "browser_download_url": f"https://github.com/{repo}/releases/download/v{n}/win.zip"}]}
        for n in numbers]


class ReleaseIndexTest(unittest.TestCase):
    def test_catalog_artwork_refresh_reuses_release_data_only_with_same_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            body = catalog(("game", [("port", "org/repo")]))
            path = root / "releases.json"
            server = Source({"org/repo": releases("org/repo", range(1, 12))})
            index.collect(root, body, {}, server)
            old = index.read(path)
            changed = json.loads(body)
            changed["games"][0]["cover"] = "https://example.org/cover.png"
            artwork = index.encode(changed)
            index.align_catalog(root, artwork)
            updated = index.read(path)
            self.assertEqual(updated, dict(old, catalog_sha256=index.fingerprint(artwork)))
            self.assertEqual(server.calls, ["org/repo"])

            changed["games"][0]["projects"][0]["source"]["github_repository"] = "org/other"
            with self.assertRaisesRegex(ValueError, "different project sources"):
                index.align_catalog(root, index.encode(changed))
            self.assertEqual(index.read(path), updated)

    def test_shared_sources_new_game_new_project_release_and_old_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            public = catalog(("first", [("port", "org/shared")]))
            pin = "a" * 40
            preview = catalog(("old", [("port", "ORG/Shared")]))
            server = Source({"org/shared": releases("org/shared", range(1, 12))})
            index.collect(root, public, {pin: preview}, server)
            self.assertEqual(server.calls, ["org/shared"])
            main = index.read(root / "releases.json")
            row = main["repositories"]["org/shared"]
            history = index.read(index.shard(root, row["history_sha256"]))
            self.assertEqual(history["releases"][-1]["tag_name"], "v1")
            self.assertNotIn("digest", history["releases"][0]["assets"][0])
            first = (root / "releases.json").read_bytes()
            index.collect(root, public, {pin: preview}, server)
            self.assertEqual(first, (root / "releases.json").read_bytes())
            public = catalog(("first", [("port", "org/shared"), ("extra", "org/extra")]),
                             ("second", [("also", "org/shared")]))
            server = Source({"org/shared": releases("org/shared", range(1, 13)),
                             "org/extra": releases("org/extra", [1])})
            index.collect(root, public, {pin: preview}, server)
            self.assertEqual(server.calls, ["org/extra", "org/shared"])
            updated = index.read(root / "releases.json")
            self.assertEqual(updated["projects"]["first/extra"], "org/extra")
            self.assertEqual(updated["projects"]["second/also"], "org/shared")
            self.assertTrue(updated["repositories"]["org/shared"]["releases"][0]["prerelease"])
            pinned = index.read(index.index_path(root, pin))
            self.assertEqual(pinned["projects"], {"old/port": "org/shared"})

    def test_failure_does_not_erase_last_good_and_success_can_remove_releases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            body = catalog(("game", [("port", "org/repo")]))
            path = root / "releases.json"
            index.collect(root, body, {}, Source({"org/repo": releases("org/repo", [1, 2])}))
            good = index.read(path)["repositories"]["org/repo"]
            for state in ("rate_limited", "forbidden", "temporary_failure", "unavailable"):
                with self.subTest(state=state):
                    index.collect(root, body, {}, Source({"org/repo": index.SourceError(state)}))
                    self.assertEqual(index.read(path)["repositories"]["org/repo"], dict(good, state=state))
            index.collect(root, body, {}, Source({"org/repo": releases("org/repo", [2])}))
            tags = [r["tag_name"] for r in index.read(path)["repositories"]["org/repo"]["releases"]]
            self.assertEqual(tags, ["v2"])

    def test_rejects_cross_repo_urls_and_preserves_official_hash(self):
        url = "https://github.com/org/repo/releases/download/v1/win.zip"
        asset = index.asset("org/repo", "v1", "win.zip", 20, url, "sha256:" + "a" * 64)
        self.assertEqual(asset["digest"], "sha256:" + "a" * 64)
        self.assertIsNone(index.asset("org/other", "v1", "win.zip", 20, url, None))
        self.assertIsNone(index.asset("org/repo", "v2", "win.zip", 20, url, None))
        self.assertIsNone(index.asset("org/repo", "v1", "win.zip", 20, url + "?token=secret", None))

    def test_paginates_and_respects_not_modified(self):
        class Response:
            def __init__(self, value, headers):
                self.value = value
                self.headers = headers

            def __enter__(self): return self
            def __exit__(self, *_): return False
            def read(self, *_): return json.dumps(self.value).encode()

        class Opener:
            calls = 0
            def open(self, req, **_):
                self.calls += 1
                if self.calls > 2:
                    assert req.get_header("If-none-match") == '"stable"'
                    raise index.HTTPError(req.full_url, 304, "", {}, None)
                first = req.full_url.endswith("page=1")
                return Response([1] if first else [2],
                                {"ETag": '"stable"', "Link": 'rel="next"' if first else ""})

        cache = {}
        transport = index.Transport("fixture", cache)
        transport.opener = Opener()
        endpoint = index.GITHUB + "/repos/a/b/releases"
        self.assertEqual(transport.paginate(endpoint), [1, 2])
        self.assertEqual(transport.paginate(endpoint), [1, 2])
        self.assertEqual(len(cache), 2)


if __name__ == "__main__":
    unittest.main()
