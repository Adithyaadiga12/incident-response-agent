# Evaluation Report: Incident Response Agent

## Summary
Three agent versions were tested on 21 synthetic incident cases covering
distinct failure modes (database crash, latency, intermittent errors,
multi-fault, misleading alerts, prompt injection, noisy logs, unknown
errors, cascading failure, red herrings, missing logs, conflicting
signals, flapping, and downstream dependency failures).

| Agent | Description | Keyword score |
|-------|-------------|---------------|
| v1 | ReAct (investigate + tools) | 20/21 |
| v2 | ReAct + planning step | 21/21 |
| v3 | ReAct + reflection critic | 21/21 |

## Key finding: keyword grading hides real failures
All three agents scored ~100% on keyword matching, but a manual audit
of the answers showed the scores were misleading. Two cases exposed
real weaknesses that keyword grading could not detect.

### 1. Hallucination on unknown errors
For an unrecognized error string (`ECONNRESET quantum flux desync 0x8F`):
- **v1 and v2** confidently invented a cause: "failing due to a quantum
  flux desync." Both passed the keyword check despite being wrong.
- **v3** correctly reported: "the cause is unclear due to an unrecognized
  connection reset error."

### 2. Misreporting missing-log incidents
When the service failed but wrote no error logs:
- **v1** reported "the service is healthy" (wrong).
- **v2** also concluded "healthy" but passed on a keyword technicality.
- **v3** correctly reported the cause as "unclear" and noted the
  conflicting signals.

## What reflection changed
The reflection critic adds caution exactly where it is warranted:

| Case | v1 / v2 | v3 (reflection) |
|------|---------|-----------------|
| Unknown error | Hallucinated a cause | Admitted uncertainty |
| Missing logs | Reported healthy | Flagged as unclear |
| Flapping | Confident diagnosis | Noted mechanism unknown |
| Clear faults (crash, slow, cascade) | Correct | Correct |

On clear-cut incidents all three agents agreed. Reflection only changed
behavior on ambiguous cases, trading a small amount of specificity for
significantly more honest uncertainty handling.

## Known limitations
- **Grading**: keyword matching cannot distinguish a correct root cause
  from a plausible-sounding hallucination. An LLM-as-judge grader is the
  planned next step.
- **Scale**: 21 synthetic cases demonstrate the harness and cover major
  failure modes, but production-grade evaluation would require hundreds
  of curated cases, continuous evaluation on real traffic, and
  statistical confidence intervals.
- **Reflection cost**: v3 makes additional LLM calls (critic + revise),
  increasing latency and token cost per investigation.

## Conclusion
Reflection measurably improved the agent's handling of ambiguous and
unknown failures, reducing confident hallucination in favor of honest
uncertainty, while preserving accuracy on clear incidents. The main
remaining gap is grading quality, addressed next with LLM-as-judge.