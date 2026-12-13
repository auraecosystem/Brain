"""Optional, isolated bridge from Brain's Python core to the R BPI engine.

The adapter is opt-in: importing Brain does not require R or extra packages.
It communicates through a bounded JSON-over-stdin/stdout subprocess protocol.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path
from typing import Any


class PredictiveBridgeError(RuntimeError):
    """Raised when the optional R prediction bridge cannot complete safely."""


class RscriptPredictiveBridge:
    """Invoke the repository's fixed R bridge script without a shell."""

    def __init__(
        self,
        script_path: str | os.PathLike[str] | None = None,
        *,
        rscript: str = "Rscript",
        timeout: float = 30.0,
        max_response_bytes: int = 2_000_000,
    ) -> None:
        if timeout <= 0 or max_response_bytes <= 0:
            raise ValueError("timeout and max_response_bytes must be positive")
        default_script = (
            Path(__file__).resolve().parents[1]
            / "integrations" / "predictive-intelligence" / "R" / "bridge.R"
        )
        self.script_path = Path(script_path) if script_path else default_script
        self.rscript = rscript
        self.timeout = timeout
        self.max_response_bytes = max_response_bytes

    def _invoke(self, request: dict[str, Any]) -> dict[str, Any]:
        if not self.script_path.is_file():
            raise PredictiveBridgeError(
                f"R bridge script not found: {self.script_path}"
            )
        try:
            payload = json.dumps(
                request, allow_nan=False, separators=(",", ":")
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("request must contain finite JSON-compatible values") from exc

        try:
            completed = subprocess.run(
                [self.rscript, str(self.script_path)],
                input=payload,
                text=True,
                capture_output=True,
                timeout=self.timeout,
                check=False,
                shell=False,
            )
        except FileNotFoundError as exc:
            raise PredictiveBridgeError(
                "Rscript was not found; install R and make Rscript available on PATH."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise PredictiveBridgeError("R prediction process timed out.") from exc
        except OSError as exc:
            raise PredictiveBridgeError(f"Could not start R prediction process: {exc}") from exc

        output = completed.stdout or ""
        if len(output.encode("utf-8")) > self.max_response_bytes:
            raise PredictiveBridgeError("R bridge response exceeded the configured size limit.")
        if completed.returncode != 0:
            detail = (completed.stderr or "").strip()[:2000]
            raise PredictiveBridgeError(
                f"R prediction failed (exit {completed.returncode}): {detail}"
            )
        try:
            result = json.loads(output)
        except json.JSONDecodeError as exc:
            raise PredictiveBridgeError("R bridge returned invalid JSON.") from exc
        if not isinstance(result, dict) or result.get("ok") is not True:
            message = result.get("error", "unknown bridge error") if isinstance(result, dict) else "invalid response shape"
            raise PredictiveBridgeError(str(message))
        return result

    def lifespan(
        self,
        lifespan_file: str | os.PathLike[str],
        newdata_file: str | os.PathLike[str] | None = None,
    ) -> dict[str, Any]:
        """Fit cohort survival model and optionally estimate supplied profiles."""
        source = Path(lifespan_file).expanduser().resolve()
        if not source.is_file():
            raise FileNotFoundError(source)
        request: dict[str, Any] = {
            "operation": "lifespan",
            "lifespan_file": str(source),
        }
        if newdata_file is not None:
            prediction_file = Path(newdata_file).expanduser().resolve()
            if not prediction_file.is_file():
                raise FileNotFoundError(prediction_file)
            request["newdata_file"] = str(prediction_file)
        return self._invoke(request)

    def creation(
        self,
        observations: list[dict[str, Any]],
        *,
        horizon: int = 5,
    ) -> dict[str, Any]:
        """Forecast annual invention counts from caller-supplied observations."""
        if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
            raise ValueError("horizon must be a positive integer")
        if not isinstance(observations, list) or len(observations) < 8:
            raise ValueError("at least 8 annual observations are required")
        required = {"year", "inventions"}
        normalized: list[dict[str, int | float]] = []
        for row in observations:
            if not isinstance(row, dict) or not required.issubset(row):
                raise ValueError("each observation requires year and inventions")
            year, count = row["year"], row["inventions"]
            if isinstance(year, bool) or not isinstance(year, int):
                raise ValueError("year must be an integer")
            if isinstance(count, bool) or not isinstance(count, (int, float)):
                raise ValueError("inventions must be numeric")
            if not math.isfinite(float(count)) or count < 0:
                raise ValueError("inventions must be finite and non-negative")
            normalized.append({"year": year, "inventions": count})
        years = [row["year"] for row in normalized]
        if len(set(years)) != len(years) or sorted(years) != list(
            range(min(years), max(years) + 1)
        ):
            raise ValueError("observations must have unique consecutive annual years")
        normalized.sort(key=lambda row: row["year"])
        return self._invoke({
            "operation": "creation",
            "horizon": horizon,
            "observations": normalized,
        })
