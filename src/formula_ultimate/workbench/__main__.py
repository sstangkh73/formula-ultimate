"""Command line entry point: ``python -m formula_ultimate.workbench``."""

from __future__ import annotations

import argparse
from collections.abc import Sequence


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m formula_ultimate.workbench",
        description="Serve the Formula Ultimate Workbench API (and the built UI).",
    )
    parser.add_argument("--host", default="127.0.0.1", help="bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="TCP port (default 8765)")
    parser.add_argument("--data-dir", default="artifacts/workbench", help="run and setup storage")
    parser.add_argument("--static-dir", default=None, help="built UI directory served at /")
    args = parser.parse_args(argv)

    import uvicorn

    from formula_ultimate.workbench.app import create_app

    app = create_app(args.data_dir, static_dir=args.static_dir)
    uvicorn.run(app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
