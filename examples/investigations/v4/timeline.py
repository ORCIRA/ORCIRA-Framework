"""Compare one measured population across bounded UTC intervals, without pooling rows."""
from datetime import datetime
from decimal import Decimal
import re


def _utc(s):
    if not isinstance(s, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", s):
        raise ValueError("Expected UTC timestamps with seconds and Z")
    return datetime.fromisoformat(s[:-1] + "+00:00")


def _number(value):
    if type(value) not in (int, float):
        raise ValueError("Expected a numeric reading")
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError("Expected a finite numeric reading")
    return number


def _reading(row, baseline):
    # Cohort identifies both subject and population. Method includes the denominator rule.
    for key in ("cohort", "metric", "unit", "method", "evidence"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError("Missing " + key)
        if key != "evidence" and row[key] != baseline[key]:
            raise ValueError("Incompatible " + key)
    if row.get("clock_verified") is not True:
        raise ValueError("Unverified clock")
    if row.get("complete", True) is not True or row.get("conflict", False) is not False:
        raise ValueError("Incomplete or disputed interval")
    return _number(row["value"])


def assess_timeline(baseline, window, samples, *, minimum_seconds, tolerance=0, criterion="within"):
    """Assess [start,end) bins equal in length to a separate, earlier baseline.

    Each row supplies start, end (YYYY-MM-DDTHH:MM:SSZ), cohort, metric, unit,
    method, evidence reference, numeric value and clock_verified=True. The caller
    establishes coverage and comparability. Set complete=False or conflict=True
    on disputed rows. No interpolation or resampling is performed.

    changed and reversed mean departure from and later return to the tolerance band.
    Recovery requires a prior breach of criterion and contiguous conforming bins.
    Confirmation is the end of the first bin establishing the requested duration.
    A gap stops the assessment. Positive results already established survive, but
    absent observations never establish a negative or an earlier recovery.
    """
    result = dict(changed="unknown", reversed="unknown", recovered="unknown",
                  recovery_start=None, recovery_confirmed=None, reason=None)
    try:
        start, end = map(_utc, window)
        a, b = _utc(baseline["start"]), _utc(baseline["end"])
        if not a < b <= start < end:
            raise ValueError("Invalid or overlapping baseline and observation windows")
        if type(minimum_seconds) is not int or minimum_seconds <= 0:
            raise ValueError("Expected a positive duration in seconds")
        if criterion not in ("within", "at_or_below", "at_or_above"):
            raise ValueError("Unknown recovery criterion")
        limit = _number(tolerance)
        if limit < 0:
            raise ValueError("Expected nonnegative tolerance")
        reference = _reading(baseline, baseline)
        # Establish bounds first so a late conflicting row cannot validate an earlier run.
        rows = sorted(((_utc(r["start"]), _utc(r["end"]), r) for r in samples),
                      key=lambda item: item[0])
        previous = start
        for left, right, row in rows:
            if not previous <= left < right <= end or right - left != b - a:
                raise ValueError("Overlapping, out-of-window or unequal intervals")
            previous = right

        cursor, breached, run = start, False, None
        for left, right, row in rows:
            if left != cursor:
                raise ValueError("Missing interval at " + cursor.isoformat())
            diff = _reading(row, baseline) - reference
            if abs(diff) > limit:
                result["changed"] = "yes"
            elif result["changed"] == "yes":
                result["reversed"] = "yes"
            healthy = {"within": abs(diff) <= limit, "at_or_below": diff <= limit,
                       "at_or_above": diff >= -limit}[criterion]
            if not healthy:
                breached, run = True, None
            elif breached and result["recovered"] != "yes":
                run = run or left
                if (right - run).total_seconds() >= minimum_seconds:
                    result.update(recovered="yes", recovery_start=run.isoformat().replace("+00:00", "Z"),
                                  recovery_confirmed=row["end"])
            cursor = right
        if cursor != end:
            raise ValueError("Missing interval at " + cursor.isoformat())
        for key in ("changed", "reversed", "recovered"):
            if result[key] == "unknown":
                result[key] = "no"
        if not breached:
            result.update(recovered="unknown", reason="No prior breach to recover from")
    except (KeyError, TypeError, ValueError) as exc:
        result["reason"] = str(exc)
    return result
