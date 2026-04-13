from __future__ import annotations

import sys

from build_metrics import (
    build_canton_table,
    build_hub_table,
    build_proxy_sector_table,
    build_qc_summary,
    export_tables,
    write_run_manifest,
)
from build_visuals import export_figures
from config import OUTPUTS_DIR
from load_data import load_project_data
from utils import ensure_output_dirs


def main() -> int:
    try:
        ensure_output_dirs([OUTPUTS_DIR])

        data = load_project_data()
        canton_table = build_canton_table(data)
        proxy_sector_table = build_proxy_sector_table(data)
        hub_table = build_hub_table(canton_table, proxy_sector_table)

        created_paths: list[str] = []
        created_paths.extend(export_tables(canton_table, hub_table))
        created_paths.extend(export_figures(data.canton_shapes, canton_table, hub_table))
        qc_summary = build_qc_summary(canton_table, hub_table, data)
        write_run_manifest(created_paths, qc_summary)
        return 0
    except Exception as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
