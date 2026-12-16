.. _publishing_guide:

**********
Publishing
**********

This guide explains how to publish a project derived from this template to
PyPI.  Because the template uses Cython-compiled extensions, the release
process is intentionally manual: the binary wheel is built locally with
``scaldys-project build all`` and uploaded with ``scaldys-project publish``.
GitHub Actions and GitLab CI/CD handle only CI quality gates, documentation deployment, and Release creation.

.. important::
   **This is a template guide.**  Every occurrence of ``scaldys-template``
   (PyPI name, hyphenated) and ``scaldys_template`` (Python package name,
   underscored) below is a placeholder.  Replace them with your own project
   name before following these steps.  ``scaldys-template`` is already
   registered on PyPI and cannot be reused.

.. contents:: On this page
   :local:
   :depth: 2


Why manual publishing?
======================

Projects derived from this template compile one or more Python modules with
Cython (configured via the ``[cython]`` section of ``scaldys-project.toml``).  The
compiled ``.pyd``/``.so`` extensions replace the original ``.py`` sources in
the distributed wheel, which is the mechanism that prevents casual inspection
of the implementation.

An automated CI workflow running ``uv build`` on a Linux runner would produce
a *pure-Python* source distribution — essentially a zip file with all ``.py``
sources intact.  Uploading that to PyPI defeats the purpose of compilation
entirely.

The alternative — building a binary wheel inside CI — would require
reproducing the full ``scaldys-project build`` pipeline (MSVC compiler,
Cython, PyInstaller, Sphinx) on a GitHub Actions runner.  This would add
significant CI complexity with no benefit: the correct binary wheel is already
produced locally as part of the normal development cycle.

Manual publishing is therefore the safe and straightforward choice:

- The binary wheel from ``scaldys-project build all`` is the only artifact
  uploaded to PyPI.
- No compiled source code is ever exposed.
- No OIDC configuration or CI secrets are required for PyPI.


Overview
========

Release workflow at a glance::

    git tag v1.0.0-rc1 && git push origin v1.0.0-rc1 # 1. full CI
    scaldys-project build all           # 2. compile + package
    scaldys-project publish             # 3. upload binary wheel to PyPI
    git tag v1.0.0 && git push origin v1.0.0 # 4. trigger Release and Pages documentation deployment

CI (``ci.yml``) runs lint, format check, type checking and the tests on Linux
for every push to a branch, and everything, also on Windows, for a release
candidate.  The build and publish steps are
deliberately absent — the binary wheel can only be produced by the local
pipeline.


Prerequisites
=============

- A `PyPI account <https://pypi.org/account/register/>`_ with 2FA enabled
  (now required by PyPI for publishing)
- A PyPI API token for your project (see Step 1)
- ``scaldys-project build all`` has been run and ``dist/`` contains a binary
  wheel
- On GitHub: the ``github-pages`` environment allows ``v*`` tags to deploy
  (once per repository, see :ref:`github_pages_tag_rule`)


Step 1 — PyPI API Token
========================

``scaldys-project publish`` calls ``uv publish`` locally.  Authentication
uses a PyPI API token:

1. Log in to `pypi.org <https://pypi.org>`_ and go to **Account settings →
   API tokens → Add API token**.
2. For the first upload, use an account-scoped token (the project does not
   exist yet on PyPI, so a project-scoped token cannot be created).  Restrict
   it to the specific project on subsequent releases.
3. Copy the token — it is shown only once.

Pass the token to the publish command via an environment variable.

On Unix (bash/zsh)::

    UV_PUBLISH_TOKEN=pypi-... scaldys-project publish

On Windows (PowerShell)::

    $env:UV_PUBLISH_TOKEN = "pypi-..."; scaldys-project publish

For permanent configuration see the `uv authentication documentation
<https://docs.astral.sh/uv/guides/publish/#authentication>`_.

.. note::
   No OIDC Trusted Publishing setup is required.  The token is used locally
   only and is never stored in the repository or CI environment.


Step 2 — Build the Binary Wheel
================================

Run the full build from the project root::

    scaldys-project build all

This compiles the Cython extensions, assembles the binary wheel, builds
documentation, and produces the Windows installer.  The wheel is written to
``dist/``::

    dist/<your_package>-1.0.0-cp313-cp313-win_amd64.whl

The platform tag (``win_amd64``, not ``none-any``) confirms this is a binary
wheel with compiled extensions.


Step 3 — Publish to PyPI
=========================

From the project root::

    scaldys-project publish

The command validates the contents of ``dist/`` before uploading:

- Exits with an error if ``dist/`` is missing or contains no wheels.
- Refuses to publish a pure-Python wheel (platform tag ``none-any``) to
  prevent accidental source code exposure.
- Refuses to publish if multiple binary wheels are found — run
  ``scaldys-project clean all`` then ``scaldys-project build all`` to
  produce a clean build.
- Calls ``uv publish <wheel>`` on the validated binary wheel.

To publish to TestPyPI first (recommended for first-time setup)::

    scaldys-project publish --test


Step 4 — Version Bump and Tag
==============================

Version is declared once in ``pyproject.toml``::

    [project]
    version = "1.0.0"

Before a release:

1. Edit ``pyproject.toml`` and bump ``version``.
2. Update ``CHANGELOG`` with the release notes.
3. Commit::

       git commit -am "Release v1.0.0"

4. Tag the commit as a release candidate, which runs full CI and releases
   nothing.  Go on when it is green; after a correction, tag ``-rc2``::

       git tag v1.0.0-rc1
       git push origin v1.0.0-rc1

5. Run Steps 2 and 3 above to build and publish the wheel.
6. Push a version tag to trigger the GitHub/GitLab Release and Pages documentation deployment::

       git tag v1.0.0
       git push origin v1.0.0

The tag push creates a GitHub/GitLab Release with auto-generated notes from the
commit history (or extracted from ``RELEASES.md`` on GitLab), and deploys the
User Guide to GitHub Pages or GitLab Pages.  PyPI has already been updated in the
previous step.


Workflow files
==============

ci.yml / .gitlab-ci.yml
-----------------------

On GitHub, a push to a branch (except ``main``) or a pull request runs the job
**linux** only.  All jobs run on a release candidate (tag ``v<x.y.z>-rc<n>``), on a
release (``release.yml`` calls this workflow) and on a manual start.  GitLab CI/CD
(``.gitlab-ci.yml``) runs its jobs on every push and merge request::

    .github/workflows/ci.yml
    .gitlab/ci/code_quality.yml
    .gitlab/ci/test.yml

Jobs:

- **linux** (GitHub) — lock file check, ``ruff check``, ``ruff format --diff``,
  mdformat, ``pyright`` and ``pytest --cov``.  On GitLab, the jobs
  **code_quality** and **test**.
- **windows**, **macos** (GitHub) — ``pytest --cov``.  macOS runs only in a public
  repository: in a private one, its minutes cost about ten times those of Linux.
- **docs** — both guides, with warnings as errors.
- **audit** — ``uv audit`` on the locked dependencies; on GitHub also every week.

No build or publish step is present in CI.  The binary wheel requires the local
``scaldys-project`` pipeline and cannot be reproduced in CI.

release.yml / .gitlab/ci/release.yml
------------------------------------

Runs when a version tag ``v<x.y.z>`` is pushed, not for a release candidate.  On
GitHub, the job **ci** runs every job of ``ci.yml`` first, and no release is created
if one fails::

    .github/workflows/release.yml
    .gitlab/ci/release.yml

.. code-block:: yaml

    # GitHub
    on:
      push:
        tags:
          - 'v[0-9]+.[0-9]+.[0-9]+'
    jobs:
      ci:
        uses: ./.github/workflows/ci.yml
        secrets: inherit
      github_release:
        name: Create GitHub Release
        needs: [ci]
        runs-on: ubuntu-latest
        permissions:
          contents: write
        steps:
          - uses: actions/checkout@v4
          - name: Create release
            env:
              GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
            run: |
              gh release create "${{ github.ref_name }}" \
                --title "${{ github.ref_name }}" \
                --generate-notes

.. code-block:: yaml

    # GitLab
    release:
      rules:
        - if: $CI_COMMIT_TAG =~ /^v[0-9]+\.[0-9]+\.[0-9]+$/

These workflows create a GitHub/GitLab Release with release notes.
They do **not** build or publish to PyPI.

docs.yml / .gitlab/ci/pages.yml
-------------------------------

Runs when a version tag ``v<x.y.z>`` is pushed or triggered manually (``workflow_dispatch`` on
GitHub Actions or ``web`` on GitLab CI/CD)::

    .github/workflows/docs.yml
    .gitlab/ci/pages.yml

Jobs:

- **deploy-docs** (GitHub Actions) — builds both guides with Sphinx, with warnings
  as errors (``-W``), then packages the User Guide (``build/user_guide/html``) and
  deploys it to GitHub Pages.  The developer guide is built only as a check.
- **pages** (GitLab CI/CD) — builds the User Guide into ``build/user_guide/html``,
  moves the output into the reserved ``public/`` directory, and automatically publishes it
  to GitLab Pages.

.. _github_pages_tag_rule:

Allow release tags to deploy to GitHub Pages
--------------------------------------------

When GitHub Pages is set to deploy from GitHub Actions, GitHub creates the
``github-pages`` environment with a rule that lets only the default branch
deploy.  ``docs.yml`` runs on a tag, so the first release of a new repository
fails with::

    Tag "v1.0.0" is not allowed to deploy to github-pages due to environment protection rules.
    The deployment was rejected or didn't satisfy other protection rules.

Allow the release tags once per repository:

1. Open **Settings → Environments → github-pages**.
2. Under **Deployment branches and tags**, keep the existing rule for the
   default branch and choose **Add deployment branch or tag rule**.
3. Select **Ref type: Tag**, enter the pattern ``v*`` and save.

Then deploy the release that failed: re-run its job from the **Actions** tab,
or start **Deploy Documentation** with **Run workflow** and pick the tag as
the ref.  GitLab needs no such step: its ``pages`` job is not restricted by
default.


.. _testpypi_dry_run_template:

TestPyPI Dry Run
================

Before the first real release it is good practice to verify the full pipeline
against `Test PyPI <https://test.pypi.org>`_.

1. Create an account on ``test.pypi.org`` and generate an API token there.
2. Set ``UV_PUBLISH_TOKEN`` to the TestPyPI token.
3. Run::

       scaldys-project publish --test

4. Confirm the package appears on
   ``https://test.pypi.org/project/<your-project>/``.
5. Revert ``UV_PUBLISH_TOKEN`` to the real PyPI token before the actual
   release.
