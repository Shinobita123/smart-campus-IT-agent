# Smart Campus IT Troubleshooting Agent

An offline, deterministic campus-network agent using the approved propositional-logic diagnosis and Uniform Cost Search (UCS) strategy. The simulated environment supports five single-fault categories and never calls a live network service.

## Setup

Requires Python 3.13. Runtime and tests use only the standard library.

```powershell
python -m venv .venv
```

## Exact commands

Run deterministic tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Run one representative supported DNS case:

```powershell
.\.venv\Scripts\python.exe -m smart_campus_agent run --case data/cases/dns_success.json
```

Run the retained U0-HW-12 evaluation and compare the three paired cases against U0-HW-11:

```powershell
.\.venv\Scripts\python.exe -m smart_campus_agent evaluate --cases data/cases/u12_evaluation.json --output results/u12_evaluation.jsonl --summary results/u12_evaluation_summary.json --compare results/u0_baseline.jsonl
```

The evaluation manifest points to nine exact JSON inputs. JSONL output retains each input, raw agent result, and full execution trace. The summary retains aggregate metrics and the paired baseline comparison. `results/u0_baseline.jsonl` is the archived pre-refinement result; do not overwrite it with the revised code.

## Agent path

1. Load a task and simulator state.
2. Observe Wi-Fi, IP, gateway, DNS, and Internet test results. A downstream test is `null` when an upstream connection prevents that test.
3. Apply propositional rules to diagnose Wi-Fi, DHCP/IP, gateway, DNS, or Internet failure.
4. Use UCS to search permitted actions by summed cost.
5. Execute one action, record its cost and state effect, observe again, and replan. A failed action is not repeated.
6. Verify all required connectivity facts and return a terminal status.

The trace exposes the agent's percepts, available actions, action costs/effects, diagnosis evidence, UCS plan and expanded states, before/after simulator state, verification, and terminal outcome. Scenario labels remain evaluator-only.

## U0-HW-11 baseline and U0-HW-12 refinement

U0-HW-11 retained three cases. Its DNS recovery-failure case tried `repair_dns` (cost 1) and `reset_network_stack` (cost 5); both simulated effects failed. The task failed at total cost 6. This result motivated U0-HW-12's `switch_dns_server` action, an independent DNS recovery option with cost 2.

The revised evaluation preserves the task, initial state, injected failures, and action limit for the three paired cases. The evaluator now expects success for the recovery case because the new action is available.

| Measure on the 3 paired cases | U0-HW-11 | U0-HW-12 revised | Direction |
|---|---:|---:|---|
| Diagnostic accuracy | 3/3 (100%) | 3/3 (100%) | Higher is better |
| Resolution success | 1/3 (33.3%) | 2/3 (66.7%) | Higher is better |
| Valid action rate | 3/3 (100%) | 3/3 (100%) | Higher is better |
| Action effectiveness | 1/3 (33.3%) | 2/3 (66.7%) | Higher is better |
| Mean action cost per case | 2.33 | 1.33 | Lower is better when success holds |

In the paired DNS recovery case, the revised agent uses `repair_dns` (cost 1, injected failure), then UCS selects `switch_dns_server` (cost 2) before the cost-5 reset. It succeeds at total cost 3 instead of failing at cost 6.

## U0-HW-12 retained evaluation

Run date: November 23, 2026. Nine deterministic environment cases cover each supported single fault, the paired DNS recovery case, simultaneous faults, an action limit, and empty task input.

| Case | Diagnosis | Terminal status | Goal met | Actions | Cost |
|---|---|---|---|---|---:|
| DNS success | DNS | `success` | Yes | `repair_dns` | 1 |
| Wi-Fi success | Wi-Fi | `success` | Yes | `reconnect_wifi` | 1 |
| DHCP success | DHCP/IP | `success` | Yes | `renew_dhcp` | 1 |
| Gateway success | Gateway | `success` | Yes | `restore_gateway` | 2 |
| Internet success | Internet | `success` | Yes | `restore_internet` | 4 |
| DNS alternate recovery | DNS | `success` | Yes | `repair_dns`, `switch_dns_server` | 3 |
| Multiple faults | Multiple faults | `unsupported_multiple_faults` | No | None | 0 |
| Wi-Fi plus DHCP, one-action limit | Wi-Fi | `action_limit` | No | `reconnect_wifi` | 1 |
| Empty task | Invalid input | `unsupported_input` | No | None | 0 |

Aggregate: diagnostic accuracy 9/9 (100%); resolution success 6/9 (66.7%); valid action rate 8/8 (100%); action-effectiveness rate 7/8 (87.5%); mean action cost 13/9 (1.44 per case); verification accuracy 9/9 (100%); mean actions 8/9 (0.89 per case); mean UCS states expanded 8/9 (0.89 per case).

## Measure definitions and interpretation

- Diagnostic accuracy = correct first diagnosis or boundary label / all cases; higher is better.
- Resolution success = cases meeting the verified all-connectivity goal / all cases; higher is better.
- Valid action rate = permitted actions executed / all actions executed; higher is better. An allowed action may still have no effect.
- Action effectiveness = actions that changed simulator state / all actions executed; higher is better.
- Mean action cost = total assigned action cost / all cases, including zero-action cases; lower is better only when solution success is maintained.
- Verification accuracy = final verification agreeing with scenario outcome / all cases; higher is better.
- Search effort = UCS states expanded per case; lower is less search work for a comparable task.

The U0-HW-12 evaluation was run twice from the same files. `results/u12_repeatability.json` records identical SHA-256 hashes for the two JSONL outputs and two summaries. There is no random component or live service, so no run-to-run variation was observed.

## Limitations and provisional recommendation evidence

The nine-case sample is small and deterministic. Each single-fault category has one ordinary success case; injected failures and action costs are simulator settings, not measured field reliability or student time. Multiple simultaneous faults are rejected. The action-limit and empty-input cases intentionally do not meet the task goal. High accuracy on these cases does not establish real-network reliability.

- Use within a defined scope: evidence supports an offline coursework demonstration. All five single-fault examples succeeded, and the repeated evaluation was byte-stable.
- Revise before broader use: the three unsuccessful/limited cases show current boundaries; expand to three cases per fault category, test varied action failures, and review costs.
- Do not use for real student support yet: recovery actions only alter a simulator, with no live network validation or real-device safety checks.

Provisional recommendation: revise before any use beyond the offline demonstration. A real-network deployment is not supported by this evaluation.

## Final-completion plan through December 3

Thanksgiving week has no project submission. Use it for any final implementation and case expansion, then reserve the remaining time for documentation, the final report, and presentation preparation.

1. Expand to 15 cases, three per fault category, including more than one symptom pattern and recovery-failure variants.
2. Compare success, action effectiveness, cost, and search effort by category. Prioritize any category with a missed diagnosis or failed recovery; do not retune costs solely to improve the aggregate average.
3. Keep multiple-fault behavior explicitly unsupported unless a tested rule and plan are added.
4. Update the final report and presentation with the expanded evidence and choose the final recommendation in U0-HW-13.

Repository: https://github.com/Shinobita123/smart-campus-IT-agent
