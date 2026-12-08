from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from financial_ops.pipeline import run_pipeline
if __name__ == "__main__":
    import json
    print(json.dumps(run_pipeline(), indent=2, default=str))
