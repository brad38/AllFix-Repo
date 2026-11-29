"""Publish Store release metadata. No packages or credentials enter the snapshot."""
import argparse
import hashlib
import json
import os
import re
import sys
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = "https://raw.githubusercontent.com/brad38/AllFix-Repo"
GITHUB = "https://api.github.com"
GITLAB = "https://gitlab.com/api/v4/projects"
KEY = re.compile(r"[a-z0-9][a-z0-9_.-]*(?:/[a-z0-9][a-z0-9_.-]*){1,7}\Z", re.I)
SHA = re.compile(r"[a-f0-9]{64}\Z")
REF = re.compile(r"[a-f0-9]{40}\Z")
RECENT = 10
MAX_PAGES = 40
MAX_BYTES = 16 * 1024 * 1024
STATES = {"ok", "pending", "unavailable", "temporary_failure", "rate_limited", "forbidden"}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def read(path, default=None):
    return json.loads(path.read_bytes()) if path.exists() else default


def write(path, value):
    data = encode(value)
    if len(data) > MAX_BYTES:
        raise ValueError(f"Snapshot exceeds size limit: {path}")
    if not path.exists() or path.read_bytes() != data:
        path.parent.mkdir(parents=True, exist_ok=True)
        staging = path.with_suffix(".tmp")
        staging.write_bytes(data)
        staging.replace(path)
    return data


def source_map(catalog):
    result = {}
    for game in catalog["games"]:
        for project in game["projects"]:
            source = project["source"]
            provider = source["provider"]
            identity = None
            if provider == "github":
                identity = source["github_repository"]
                if project["id"] == "sonic-1-forever-sonic-2-absolute":
                    identity = "TeamForeverDev/Sonic1Forever"
                if not isinstance(identity, str) or not KEY.fullmatch(identity) or identity.count("/") != 1:
                    raise ValueError(f"Invalid GitHub source: {project['id']}")
            elif provider == "gitlab":
                url = urlsplit(source["url"])
                repo = url.path.split("/-/")[0].strip("/")
                if url.netloc != "gitlab.com" or url.scheme != "https" or not KEY.fullmatch(repo):
                    raise ValueError(f"Invalid GitLab source: {project['id']}")
                identity = "gitlab:" + repo
            result[game["id"] + "/" + project["id"]] = identity.lower() if identity else None
    return result


def timestamp():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class SourceError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


class Transport:
    def __init__(self, token, pages):
        self.token = token
        self.pages = pages
        self.cooldowns = {}
        self.opener = build_opener(NoRedirect())

    def get(self, url):
        host = urlsplit(url).netloc
        if host not in ("api.github.com", "gitlab.com", "raw.githubusercontent.com"):
            raise ValueError("Invalid API host")
        if self.cooldowns.get(host, 0) > time.time():
            raise SourceError("rate_limited")
        headers = {"User-Agent": "AllFix-Release-Index", "Accept": "application/json"}
        if host == "api.github.com" and self.token:
            headers["Authorization"] = "Bearer " + self.token
            headers["Accept"] = "application/vnd.github+json"
        previous = self.pages.get(url, {})
        if previous.get("etag"):
            headers["If-None-Match"] = previous["etag"]
        elif previous.get("modified"):
            headers["If-Modified-Since"] = previous["modified"]
        try:
            with self.opener.open(Request(url, headers=headers), timeout=15) as response:
                data = response.read(MAX_BYTES + 1)
                if len(data) > MAX_BYTES:
                    raise SourceError("temporary_failure")
                value = json.loads(data)
                info = {"etag": response.headers.get("ETag"), "modified": response.headers.get("Last-Modified"),
                        "next": ("rel=\"next\"" in response.headers.get("Link", "") or
                                 bool(response.headers.get("X-Next-Page", ""))),
                        "value": value}
                if info["etag"] or info["modified"]:
                    self.pages[url] = info
                return value, info["next"]
        except HTTPError as error:
            with error:
                if error.code == 304 and "value" in previous:
                    return previous["value"], previous["next"]
                body = error.read(4096).lower()
                limited = (error.code == 429 or error.code == 403 and
                           (error.headers.get("X-RateLimit-Remaining") == "0" or
                            "Retry-After" in error.headers or b"rate limit" in body))
                if limited:
                    retry = error.headers.get("Retry-After", "")
                    reset = error.headers.get("X-RateLimit-Reset", "")
                    self.cooldowns[host] = max(time.time() + (int(retry) if retry.isdecimal() else 60),
                                               int(reset) if reset.isdecimal() else 0)
                    raise SourceError("rate_limited") from None
                if error.code in (404, 410):
                    raise SourceError("unavailable") from None
                if error.code in (401, 403):
                    raise SourceError("forbidden") from None
                raise SourceError("temporary_failure") from None
        except (URLError, TimeoutError, OSError, ValueError):
            raise SourceError("temporary_failure") from None

    def paginate(self, url):
        result = []
        page_size = 100
        for page in range(1, MAX_PAGES + 1):
            data, has_next = self.get(f"{url}{'&' if '?' in url else '?'}per_page={page_size}&page={page}")
            if not isinstance(data, list):
                raise SourceError("temporary_failure")
            result.extend(data)
            if not has_next and len(data) < page_size:
                return result
        raise SourceError("temporary_failure")


def valid_tag(tag):
    return (isinstance(tag, str) and 0 < len(tag) <= 200 and
            tag not in (".", "..") and not any(ord(c) < 32 or ord(c) == 127 for c in tag))


def official_asset(repository, tag, href, name):
    if not isinstance(href, str) or not isinstance(name, str) or len(name) not in range(1, 201):
        return False
    if any(c in name for c in ("/", "\\", ":")) or any(ord(c) < 32 for c in name):
        return False
    url = urlsplit(href)
    if url.scheme != "https" or url.query or url.fragment:
        return False
    path = unquote(url.path)
    if repository.startswith("gitlab:"):
        return (url.netloc == "gitlab.com" and
                re.fullmatch("/" + re.escape(repository[7:]) + r"/-/package_files/[1-9][0-9]*/download",
                             path, re.I) is not None)
    prefix = "/" + repository + "/releases/download/"
    return (url.netloc == "github.com" and path[:len(prefix)].lower() == prefix and
            path[len(prefix):] == tag + "/" + name)


def asset(repository, tag, name, size, href, digest):
    if type(size) is not int or not 0 < size < 2**63 or not official_asset(repository, tag, href, name):
        return None
    value = {"name": name, "size": size, "browser_download_url": href}
    if isinstance(digest, str) and digest.startswith("sha256:") and SHA.fullmatch(digest[7:].lower()):
        value["digest"] = digest.lower()
    return value


def gitlab_assets(repo, project, release, transport):
    tag = release["tag_name"]
    links = {}
    for link in release.get("assets", {}).get("links", []):
        href = link.get("url")
        if official_asset(repo, tag, href, "package"):
            links[int(urlsplit(href).path.split("/")[-2])] = href
    if not links:
        return []
    version = re.sub(r"^[vV](?=[0-9])", "", tag)
    packages = transport.paginate(f"{project}/packages?package_type=generic&package_version={quote(version, safe='')}")
    result = []
    for package in packages:
        if package.get("status") != "default" or package.get("version") not in (version, tag):
            continue
        package_id = int(package["id"])
        for file in transport.paginate(f"{project}/packages/{package_id}/package_files"):
            file_id = file["id"]
            sha = file.get("file_sha256") or ""
            if file_id not in links or file.get("package_id") != package_id or not SHA.fullmatch(sha.lower()):
                continue
            record = asset(repo, tag, file["file_name"], file["size"], links[file_id], "sha256:" + sha)
            if record:
                result.append(record)
                del links[file_id]
        if not links:
            break
    if links:
        raise SourceError("temporary_failure")
    return result


def releases(repo, transport):
    gitlab = repo.startswith("gitlab:")
    project = f"{GITLAB}/{quote(repo[7:], safe='')}" if gitlab else f"{GITHUB}/repos/{repo}"
    values = {}
    for release in transport.paginate(f"{project}/releases"):
        if not isinstance(release, dict) or not valid_tag(release.get("tag_name")):
            raise SourceError("temporary_failure")
        tag = release["tag_name"]
        if release.get("upcoming_release" if gitlab else "draft", False):
            continue
        if gitlab:
            files = gitlab_assets(repo, project, release, transport)
            prerelease = bool(re.search(r"alpha|beta|rc|preview", tag, re.I))
        else:
            raw_assets = release["assets"]
            if len(raw_assets) >= 100 and type(release.get("id")) is int:
                raw_assets = transport.paginate(f"{project}/releases/{release['id']}/assets")
            files = [file for item in raw_assets if item.get("state") in (None, "uploaded")
                     if (file := asset(repo, tag, item["name"], item["size"],
                                       item["browser_download_url"], item.get("digest")))]
            prerelease = release["prerelease"]
        date = release["released_at" if gitlab else "published_at"]
        if not isinstance(date, str) or datetime.fromisoformat(date.replace("Z", "+00:00")).tzinfo is None:
            raise SourceError("temporary_failure")
        values.setdefault(tag, {"tag_name": tag, "name": release.get("name") or tag, "published_at": date,
                                "draft": False, "prerelease": prerelease,
                                "html_url": (f"https://gitlab.com/{repo[7:]}/-/releases/{quote(tag, safe='')}"
                                             if gitlab else release["html_url"]),
                                "assets": sorted(files, key=lambda item: item["name"])})
    return sorted(values.values(), key=lambda item: (item["published_at"], item["tag_name"]), reverse=True)


def shard(root, digest):
    return root / "release-history" / (digest + ".json")


def collect(root, catalog, previews, transport, seed=False):
    project_maps = {ref: source_map(json.loads(data)) for ref, data in previews.items()}
    project_maps[""] = source_map(json.loads(catalog))
    old = {}
    for ref in project_maps:
        path = index_path(root, ref)
        old.update(read(path, {}).get("repositories", {}))
    repositories = {}
    now = timestamp()
    for repo in sorted({key for projects in project_maps.values() for key in projects.values() if key}):
        prior = old.get(repo, {"updated_at": None, "history_sha256": None, "releases": []})
        try:
            if seed:
                raise SourceError("pending")
            full = releases(repo, transport)
            digest = None
            if len(full) > RECENT:
                history = {"schema_version": 1, "repository": repo, "releases": full}
                digest = fingerprint(encode(history))
                write(shard(root, digest), history)
            current = {"state": "ok", "releases": full[:RECENT], "history_sha256": digest}
            comparable = {key: val for key, val in prior.items() if key != "updated_at"}
            current["updated_at"] = prior["updated_at"] if current == comparable else now
            repositories[repo] = current
        except SourceError as error:
            repositories[repo] = dict(prior, state=str(error))
            if not seed:
                print(f"{repo}: {error}", file=sys.stderr)
        except (KeyError, IndexError, AttributeError, TypeError, ValueError):
            repositories[repo] = dict(prior, state="temporary_failure")
            print(f"{repo}: malformed response", file=sys.stderr)
    for ref, projects in project_maps.items():
        path = index_path(root, ref)
        previous = read(path, {})
        current = {"schema_version": 1, "catalog_ref": ref or None,
                   "catalog_sha256": fingerprint(previews[ref] if ref else catalog),
                   "projects": projects, "repositories": {key: repositories[key]
                                                           for key in sorted({k for k in projects.values() if k})}}
        if current == {key: val for key, val in previous.items() if key != "updated_at"}:
            current["updated_at"] = previous["updated_at"]
        else:
            current["updated_at"] = now
        write(path, current)
        validate(path, projects, ref or None, current["catalog_sha256"], root)
    active = {row["history_sha256"] for row in repositories.values() if row["history_sha256"]}
    # Keep old content-addressed shards available to clients with an older manifest.
    expired = time.time() - 7 * 86400
    for path in (root / "release-history").glob("*.json"):
        if path.stem in active:
            continue
        commit_time = subprocess.run(
            ["git", "log", "-1", "--format=%ct", "--", str(path.relative_to(root))],
            cwd=root, capture_output=True, text=True, check=False).stdout.strip()
        if commit_time.isdecimal() and int(commit_time) < expired:
            path.unlink()


def index_path(root, ref):
    return root / "release-previews" / ref / "releases.json" if ref else root / "releases.json"


def validate(path, projects, ref, catalog_hash, root):
    index = read(path)
    if (index["schema_version"] != 1 or index["catalog_ref"] != ref or
            index["catalog_sha256"] != catalog_hash or index["projects"] != projects or
            set(index["repositories"]) != {r for r in projects.values() if r}):
        raise ValueError(f"Inconsistent index: {path}")
    for repo, entry in index["repositories"].items():
        if entry["state"] not in STATES or len(entry["releases"]) > RECENT:
            raise ValueError(f"Invalid source state: {repo}")
        history = entry["history_sha256"]
        all_releases = entry["releases"]
        if history is not None:
            if not SHA.fullmatch(history):
                raise ValueError("Invalid history hash")
            data = shard(root, history).read_bytes()
            document = json.loads(data)
            if (fingerprint(data) != history or document["schema_version"] != 1 or document["repository"] != repo or
                    document["releases"][:RECENT] != all_releases):
                raise ValueError(f"Inconsistent history: {repo}")
            all_releases = document["releases"]
        tags = set()
        for release in all_releases:
            tag = release["tag_name"]
            if not valid_tag(tag) or tag in tags or release["draft"] or type(release["prerelease"]) is not bool:
                raise ValueError(f"Invalid tag for {repo}: {tag}")
            tags.add(tag)
            for file in release["assets"]:
                if asset(repo, tag, file["name"], file["size"], file["browser_download_url"],
                         file.get("digest")) != file:
                    raise ValueError(f"Invalid official asset: {repo}/{tag}")


def align_catalog(root, catalog):
    """Pair a presentation-only catalog change with the existing release metadata."""
    path = index_path(root, "")
    current = read(path)
    projects = source_map(json.loads(catalog))
    if current is None or current["projects"] != projects:
        raise ValueError("Collect releases before publishing a catalog with different project sources")
    validate(path, projects, None, current["catalog_sha256"], root)
    current["catalog_sha256"] = fingerprint(catalog)
    write(path, current)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--http-cache", type=Path)
    parser.add_argument("--seed", action="store_true", help="Generate an honest pending snapshot without calling project APIs")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--align-catalog", action="store_true",
                        help="Update the catalog hash without querying sources when the project mapping is unchanged")
    parser.add_argument("--allow-pending-catalog", action="store_true")
    args = parser.parse_args()
    root = args.root
    catalog = (root / "catalog.json").read_bytes().replace(b"\r\n", b"\n")
    if args.align_catalog:
        align_catalog(root, catalog)
        return
    refs = read(root / "release-preview-refs.json", [])
    if any(not isinstance(ref, str) or not REF.fullmatch(ref) for ref in refs):
        parser.error("Invalid preview ref")
    if args.validate:
        path = index_path(root, "")
        current = read(path, {})
        if args.allow_pending_catalog and not current:
            print("Release index has not been published.")
            return
        if args.allow_pending_catalog and current["catalog_sha256"] != fingerprint(catalog):
            print("Release metadata is pending for this catalog revision.")
            validate(path, current["projects"], None, current["catalog_sha256"], root)
        else:
            validate(path, source_map(json.loads(catalog)), None, fingerprint(catalog), root)
        for ref in refs:
            path = index_path(root, ref)
            index = read(path)
            validate(path, index["projects"], ref, index["catalog_sha256"], root)
        return
    token = os.environ.get("GITHUB_TOKEN")
    if not token and not args.seed:
        parser.error("GITHUB_TOKEN is required in the runner")
    pages = read(args.http_cache, {}) if args.http_cache else {}
    transport = Transport(token, pages)
    previews = {}
    for ref in refs:
        with transport.opener.open(f"{ROOT}/{ref}/catalog.json", timeout=20) as response:
            previews[ref] = response.read(MAX_BYTES)
    collect(root, catalog, previews, transport, args.seed)
    if args.http_cache:
        args.http_cache.parent.mkdir(parents=True, exist_ok=True)
        args.http_cache.write_bytes(encode(pages))


if __name__ == "__main__":
    main()
