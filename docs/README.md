# Documentation

| Where | What |
|---|---|
| [`user_guide/`](user_guide/source/index.rst) | Sphinx user guide: installation, commands, configuration. |
| [`developer_guide/`](developer_guide/source/index.rst) | Sphinx developer guide: architecture walkthrough, contributing, topics. |
| [`design/`](design/architecture.md) | Design documents: requirements and the reasons behind the structure. |
| [`adr/`](adr/README.md) | Architecture Decision Records, one per significant decision. |

Build both guides with warnings as errors:

```bash
uv run sphinx-build -W -b html docs/user_guide/source build/user_guide/html
uv run sphinx-build -W -b html docs/developer_guide/source build/developer_guide/html
```
