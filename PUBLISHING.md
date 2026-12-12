# Publishing `preflight-sci` to PyPI

A step-by-step checklist to get this package installable with `pip install preflight-sci`.

- **Distribution name:** `preflight-sci` (confirmed **available** on PyPI; `preflight` is taken).
- **Import name:** `preflight` (unchanged — users write `import preflight`).
- **Current version:** `0.1.0`

Legend: 🧑 = you must do it (account / credentials / external publish — owner-only).
⚙️ = mechanical repo change (can be prepped in-repo and reviewed before you push).

---

## 0. Prerequisites (one-time)

- [ ] 🧑 The GitHub repo is **public** and clean (done: MIT, no real email in history, 20 tests pass).
- [ ] 🧑 Create a PyPI account at <https://pypi.org/account/register/> and **enable 2FA** (required to upload).
- [ ] 🧑 Create a **TestPyPI** account too at <https://test.pypi.org/account/register/> (for a dry run).
- [ ] ⚙️ Local tooling: `python -m pip install --upgrade build twine`.

---

## 1. Finalize package metadata (⚙️, before first build)

> ✅ **Applied.** `pyproject.toml` now has `authors` (name only), `classifiers`,
> `[project.urls]`, and `license-files = ["LICENSE"]`; `build-system` requires
> `setuptools>=77` (needed for the SPDX `license` string + `license-files`). Verified:
> `python -m build` succeeds and `twine check` passes both artifacts.

The block that was applied (none exposes your email — author is name-only on purpose):

```toml
[project]
# ...existing fields...
authors = [{ name = "Prasad Akula" }]      # name only — no email, keeps it private
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Science/Research",
    # NOTE: no "License :: OSI Approved :: MIT License" classifier — we use the SPDX
    # `license = "MIT"` string (PEP 639), and modern setuptools rejects having both.
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.9",
    "Topic :: Scientific/Engineering",
    "Topic :: Scientific/Engineering :: Information Analysis",
]

[project.urls]
Homepage = "https://github.com/AKULA-PRASAD/preflight"
Repository = "https://github.com/AKULA-PRASAD/preflight"
Issues = "https://github.com/AKULA-PRASAD/preflight/issues"
```

- [ ] ⚙️ Add the block above to `pyproject.toml`.
- [ ] ⚙️ Confirm `version = "0.1.0"` in `pyproject.toml` matches `__version__` in
      `src/preflight/__init__.py` (they must agree — they do now).
- [ ] ⚙️ `license = "MIT"` + the `LICENSE` file are present (done).
- [ ] ⚙️ Decide on the public API surface: everything in `__all__` is what users import.

---

## 2. Build the distributions (⚙️)

```bash
cd /path/to/preflight
rm -rf dist build *.egg-info src/*.egg-info
python -m build          # produces dist/preflight_sci-0.1.0.tar.gz (sdist) + ...-py3-none-any.whl
```

- [ ] ⚙️ Both an **sdist** (`.tar.gz`) and a **wheel** (`.whl`) appear in `dist/`.
- [ ] ⚙️ `twine check dist/*` passes (validates the README renders on PyPI).
- [ ] ⚙️ Sanity-check the sdist contains only intended files:
      `tar tzf dist/preflight_sci-0.1.0.tar.gz` — **no** `__pycache__`, no `.pyc`,
      no stray private docs. (The `.gitignore` already keeps these out of git; verify the
      sdist too.)

---

## 3. Dry run on TestPyPI (🧑 upload + ⚙️ verify)

```bash
python -m twine upload --repository testpypi dist/*
# then, in a clean virtualenv:
python -m venv /tmp/preflight-test && source /tmp/preflight-test/bin/activate
pip install --index-url https://test.pypi.org/simple/ \
            --extra-index-url https://pypi.org/simple/ preflight-sci
python -c "import preflight; print(preflight.__version__); print(preflight.__all__)"
python -c "from preflight import fingerprint, decide, calibration_aware_bootstrap, run_gates; print('ok')"
deactivate
```

- [ ] 🧑 Upload to TestPyPI succeeds (you'll authenticate with a TestPyPI token).
- [ ] ⚙️ Fresh-venv install works and the import line prints `0.1.0`.
- [ ] ⚙️ The TestPyPI project page renders the README with no formatting errors.

---

## 4. Publish to real PyPI (🧑)

**Pick ONE auth method:**

**Option A — Trusted Publishing via GitHub Actions (recommended, no stored secrets).**
- [ ] 🧑 On PyPI: project → *Publishing* → add a **trusted publisher** pointing at
      `AKULA-PRASAD/preflight`, workflow `release.yml`, environment `pypi`.
- [x] ⚙️ `.github/workflows/release.yml` is **in the repo** — on a `v*` tag it installs,
      runs the tests, builds, `twine check`s, then publishes via OIDC (no stored token).
- [ ] 🧑 Push a tag (step 6) — the workflow publishes automatically.

**Option B — Manual upload with an API token.**
- [ ] 🧑 Create a **scoped API token** on PyPI (project-scoped once the project exists; until
      then, account-scoped for the first upload). Store it in `~/.pypirc` or paste at prompt.
- [ ] 🧑 `python -m twine upload dist/*`  → authenticate with `__token__` + the token.
- [ ] ⚠️ Never commit the token. Never paste it into chat. It is not something I can hold.

---

## 5. Verify the live release (⚙️)

```bash
python -m venv /tmp/preflight-live && source /tmp/preflight-live/bin/activate
pip install preflight-sci
python -c "import preflight; print(preflight.__version__)"
deactivate
```

- [ ] ⚙️ `pip install preflight-sci` works from the real index.
- [ ] ⚙️ <https://pypi.org/project/preflight-sci/> shows the README, MIT license, and links.

---

## 6. Tag the release & cut a GitHub Release (🧑)

```bash
git tag -a v0.1.0 -m "preflight-sci 0.1.0"
git push origin v0.1.0
```

- [ ] 🧑 Push the tag (this session can't push tags/releases — you do this locally).
- [ ] 🧑 Create a GitHub Release from the tag with short notes.
- [ ] ⚙️ Add install + PyPI badges to `README.md` (I can draft the badge row).

---

## 7. For the next version (reference)

PyPI **immutably** rejects re-uploading an existing version. To release a fix:
1. ⚙️ Bump `version` in **both** `pyproject.toml` and `__init__.py`.
2. ⚙️ Rebuild, `twine check`, (optional TestPyPI), upload.
3. 🧑 Tag `vX.Y.Z` and release.

Use semantic versioning: `0.1.x` for fixes, `0.2.0` for new features, `1.0.0` when the API
is stable.

---

### What I can prep for you on request
- The `pyproject.toml` metadata block (§1) applied and committed.
- The `.github/workflows/release.yml` trusted-publishing workflow (§4A).
- The README badge row (§6).
- A `CHANGELOG.md` seeded with `0.1.0`.

### What only you can do (owner-only, by design)
- Create PyPI / TestPyPI accounts and enable 2FA.
- Hold API tokens / configure the trusted publisher.
- Run the actual `twine upload` (external publish).
- Push git tags and cut GitHub Releases.
