"""Generate the repository's deterministic demo vehicle GLB.

Usage: ``python scripts/make_demo_vehicle_glb.py --output artifacts/demo_vehicle.glb``.
"""

from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from formula_ultimate.workbench.demo_model import main
if __name__ == "__main__":
    main()
