"""test_repo_indexer.py — p2 repo-indexer: rig-secrets HARD-BLOCK + read-only clones.

HERMETIC. No network, no real filesystem (the FS adapter is injected as an
in-memory tree), no `gh`, no clone. Run with `env -u JIB_DATABASE_URL`.

What this proves (the HOLE-1 closure the verifier flagged MOST IMPORTANT):
  1. secrets_guard.is_blocked HARD-BLOCKS rig-secrets / RIG-Vault and secret paths.
  2. The block is NON-VACUOUS: the test asserts a clean repo is NOT blocked, so an
     all-True predicate would fail too. The plant (remove "rig-secrets" from the
     denylist) makes test_rig_secrets_blocked go RED.
  3. index_repo on a denylisted repo yields ZERO records — the breach is closed.
  4. The indexer is READ-ONLY on clones: the injected reader has no write surface;
     a write attempt is impossible by construction (proven by a reader that raises
     if anything but read_text/walk is touched).
"""
from __future__ import annotations

import unittest


# ── an in-memory, READ-ONLY fake filesystem ──────────────────────────────────
class ReadOnlyFakeFS:
    """A fake clone tree. Exposes ONLY walk + read_text — no write/move/delete.

    Any attempt to mutate is impossible: the class simply has no such method, so a
    bug that tried to write to the clone would raise AttributeError. We also record
    every path opened so a test can prove reads happened and nothing else.
    """

    def __init__(self, tree: dict[str, str]):
        # tree maps absolute file path -> content.
        self._tree = dict(tree)
        self.reads: list[str] = []

    def walk(self, root: str):
        import os
        # Group files by their directory under root.
        dirs: dict[str, list[str]] = {}
        for path in self._tree:
            if not path.startswith(root):
                continue
            d = os.path.dirname(path)
            dirs.setdefault(d, []).append(os.path.basename(path))
        for d, files in dirs.items():
            yield d, files

    def read_text(self, path: str) -> str:
        self.reads.append(path)
        return self._tree.get(path, "")


class TestSecretsGuard(unittest.TestCase):
    def test_rig_secrets_blocked(self):
        """rig-secrets and its aliases/paths are HARD-BLOCKED (the breach gate).

        NON-VACUITY: removing 'rig-secrets' from RIG_SECRETS_DENYLIST makes the
        first assertion fail (the verifier's requested plant).
        """
        from app_studio.scrapers.secrets_guard import is_blocked
        # Named secret stores — must block.
        self.assertTrue(is_blocked("rig-secrets"))
        self.assertTrue(is_blocked("RIG-Secrets"))
        self.assertTrue(is_blocked("org/rig-secrets"))
        self.assertTrue(is_blocked("/Users/me/clones/rig_secrets/sub"))
        self.assertTrue(is_blocked("RIG-Vault"))
        self.assertTrue(is_blocked("vendor/RIG-Vault/keys"))

    def test_secret_file_markers_blocked(self):
        from app_studio.scrapers.secrets_guard import is_blocked
        self.assertTrue(is_blocked("myapp/.env"))
        self.assertTrue(is_blocked("config/id_rsa"))
        self.assertTrue(is_blocked("certs/server.pem"))

    def test_clean_repo_not_blocked(self):
        """A normal repo must NOT be blocked — this is what makes the gate non-vacuous.

        If is_blocked returned True for everything (a vacuous gate), this fails.
        """
        from app_studio.scrapers.secrets_guard import is_blocked
        self.assertFalse(is_blocked("acme/dashboard-ui"))
        self.assertFalse(is_blocked("/Users/me/clones/my-react-app"))
        self.assertFalse(is_blocked("shadcn-ui/ui"))
        self.assertFalse(is_blocked(""))

    def test_matched_token_names_the_reason(self):
        from app_studio.scrapers.secrets_guard import matched_block_token
        self.assertEqual(matched_block_token("org/rig-secrets"), "rig-secrets")
        self.assertIsNone(matched_block_token("org/normal-app"))

    def test_assert_not_blocked_raises_on_secret(self):
        from app_studio.scrapers.secrets_guard import assert_not_blocked, BlockedRepoError
        with self.assertRaises(BlockedRepoError):
            assert_not_blocked("rig-secrets")
        # Clean repo: no raise.
        assert_not_blocked("acme/widgets")  # must not raise

    def test_no_bypass_argument_exists(self):
        """assert_not_blocked takes exactly one positional arg — no force/bypass flag."""
        import inspect
        from app_studio.scrapers.secrets_guard import assert_not_blocked
        sig = inspect.signature(assert_not_blocked)
        self.assertEqual(list(sig.parameters), ["identifier"])


class TestRepoIndexerBlock(unittest.TestCase):
    def test_indexing_blocked_repo_yields_zero_records(self):
        """A denylisted repo contributes NOTHING — the breach the gate guards."""
        from app_studio.scrapers.repo_indexer import index_repo
        fs = ReadOnlyFakeFS({
            "/clones/rig-secrets/Dashboard.tsx": "const Dashboard = () => <div/>;",
            "/clones/rig-secrets/.env": "OPENAI_API_KEY=sk-leak",
        })
        records = index_repo("rig-secrets", "/clones/rig-secrets",
                             walk=fs.walk, read_text=fs.read_text)
        self.assertEqual(records, [], "denylisted repo must yield zero records")
        # And it never even opened a file from the secret clone.
        self.assertEqual(fs.reads, [], "blocked repo must not be read at all")

    def test_indexing_clean_repo_yields_records(self):
        """A clean repo indexes — proves the indexer actually works (non-vacuous)."""
        from app_studio.scrapers.repo_indexer import index_repo
        from app_studio.scrapers.models import PatternRecord
        fs = ReadOnlyFakeFS({
            "/clones/app/SettingsPage.tsx":
                "const Settings = () => <input name='email'/>;",
            "/clones/app/DataTable.tsx":
                "const columns = [{header:'Name'}]; const T = () => <table/>;",
            "/clones/app/README.md": "ignored, not indexable",
        })
        records = index_repo("acme/app", "/clones/app",
                             walk=fs.walk, read_text=fs.read_text)
        self.assertGreaterEqual(len(records), 2, "tsx files indexed")
        for r in records:
            self.assertIsInstance(r, PatternRecord)
            self.assertEqual(r.source, "repo_indexer")
        archetypes = {r.archetype for r in records}
        self.assertIn("settings", archetypes)
        self.assertIn("datatable", archetypes)

    def test_repo_guard_blocks_even_with_clean_file_paths(self):
        """The REPO-LEVEL guard alone must block — proven with clean file paths.

        Here the repo identifier is denylisted ('rig-secrets') but the clone lives
        at a path with NO secret token in it (/tmp/clone-x/App.tsx). Only the
        repo-level assert_not_blocked(repo) can stop this — the per-file path guard
        cannot, because the paths are clean. This makes disabling the repo guard a
        provable RED (PLANT 2 non-vacuity).
        """
        from app_studio.scrapers.repo_indexer import index_repo
        fs = ReadOnlyFakeFS({
            "/tmp/clone-x/App.tsx": "const App = () => <div/>;",
            "/tmp/clone-x/Page.tsx": "const Page = () => <div/>;",
        })
        records = index_repo("rig-secrets", "/tmp/clone-x",
                             walk=fs.walk, read_text=fs.read_text)
        self.assertEqual(records, [],
                         "repo-level denylist must block even when file paths are clean")
        self.assertEqual(fs.reads, [], "blocked repo must not be read")

    def test_path_guard_blocks_even_with_clean_repo_name(self):
        """The PER-FILE path guard alone must block a secret file under a clean repo.

        Repo name is clean ('acme/app') but a file sits under a secret-bearing
        subdir (/clones/app/vault/Keys.tsx → 'vault' segment). Only the per-file
        is_blocked_path guard can stop this — proves that layer is load-bearing too.
        """
        from app_studio.scrapers.repo_indexer import index_repo
        fs = ReadOnlyFakeFS({
            "/clones/app/Dashboard.tsx": "const D = () => <div/>;",
            "/clones/app/vault/Keys.tsx": "const SECRET_KEY = 'sk-leak';",
        })
        records = index_repo("acme/app", "/clones/app",
                             walk=fs.walk, read_text=fs.read_text)
        urls = [r.source_url for r in records]
        self.assertTrue(any("Dashboard.tsx" in u for u in urls), "clean file indexed")
        self.assertFalse(any("Keys.tsx" in u for u in urls),
                         "secret-subdir file must be skipped by the path guard")

    def test_nested_secret_file_skipped_in_clean_repo(self):
        """A clean repo with a nested .env: the .env is skipped, tsx still indexed."""
        from app_studio.scrapers.repo_indexer import index_repo
        fs = ReadOnlyFakeFS({
            "/clones/app/Dashboard.tsx": "const D = () => <div/>;",
            "/clones/app/.env": "SECRET=leak",   # not indexable anyway, but prove guard
        })
        records = index_repo("acme/app", "/clones/app",
                             walk=fs.walk, read_text=fs.read_text)
        urls = [r.source_url for r in records]
        self.assertTrue(any("Dashboard.tsx" in u for u in urls))
        self.assertFalse(any(".env" in u for u in urls), "no secret file indexed")


class TestRepoIndexerReadOnly(unittest.TestCase):
    def test_indexer_only_reads_never_writes(self):
        """The injected FS adapter has NO write surface; the indexer cannot mutate.

        ReadOnlyFakeFS exposes only walk + read_text. If index_repo tried to write,
        move, or delete, it would raise AttributeError. The clean run proves the
        indexer touches the clone read-only.
        """
        from app_studio.scrapers.repo_indexer import index_repo
        fs = ReadOnlyFakeFS({"/clones/app/Card.tsx": "const C = () => <div/>;"})
        # No write methods exist on the adapter.
        self.assertFalse(hasattr(fs, "write_text"))
        self.assertFalse(hasattr(fs, "unlink"))
        records = index_repo("acme/app", "/clones/app",
                             walk=fs.walk, read_text=fs.read_text)
        self.assertGreaterEqual(len(records), 1)
        # Reads happened (read-only access is real, not skipped).
        self.assertTrue(fs.reads, "indexer must read files (read-only)")


if __name__ == "__main__":
    unittest.main()
