# Smart Campus IT Troubleshooting Agent

An offline, deterministic agent prototype for helping university students understand and troubleshoot simulated campus-network failures. Its default mode diagnoses Wi-Fi, DHCP/IP, gateway, DNS, and upstream Internet conditions with logic rules, selects actions with Uniform Cost Search, and verifies the final state. An optional experimental run mode can ask a configured LLM server to choose among currently available simulated actions. Neither mode connects to campus networks or executes commands on student devices.

## Intended use and decision boundary

The intended user is a university student who needs an explanation and a guided response to a campus connectivity problem. The implemented system is a coursework simulator, not a live support tool. It can demonstrate diagnoses and recovery in five modeled fault categories. It does not handle arbitrary faults or direct changes to real devices, routers, or campus infrastructure.

## PEAS

| Element | Definition |
|---|---|
| Performance | Correct initial diagnosis; verified all-connectivity goal when the simulator permits recovery; valid actions; low simulated action cost; explicit terminal result for failure and unsupported input. |
| Environment | Deterministic offline campus-network simulator with five Boolean facts, partially observable downstream checks, action costs, and configurable action failures. |
| Actuators | `reconnect_wifi`, `renew_dhcp`, `restore_gateway`, `repair_dns`, `switch_dns_server`, `restore_internet`, and `reset_network_stack`. |
| Sensors | Wi-Fi status, valid-IP check, gateway reachability, DNS result, Internet result, and the effect of the previous action. A downstream check is `null` if an upstream connection prevents the test. |

## Agent and environment flow

```text
Task + initial state
        |
        v
Simulated network --observe--> Percepts + available actions
        ^                                  |
        |                                  v
State effects <-- Execute one action <-- UCS plan <-- Logic diagnosis
        |                                  |
        +------------- observe again ------+
                           |
                           v
      Verify connectivity -> success or named terminal outcome
```

The agent uses propositional rules to diagnose one visible fault at a time. Uniform Cost Search (UCS) searches legal action effects and selects the plan with the lowest summed simulated cost. The application-controlled loop executes one action, records its effect, observes again, and replans. This strategy fits a small, finite environment with explicit facts, action preconditions, effects, and costs. Sequentially hidden faults can be diagnosed after an upstream repair reveals them. Two simultaneously visible faults are explicitly unsupported.

The task string is checked for non-empty input and recorded for context; it is not parsed for meaning. The default `ucs` mode and all retained baseline/final evaluations use local logic and Uniform Cost Search without an LLM. The optional `llm` mode keeps diagnosis local, asks the model to select from the simulator's available actions, validates the selection, and falls back to the UCS choice if configuration, network, or response validation fails.

## Setup, run, tests, and final evaluation

Requires Python 3.13. The application and tests use only the Python standard library.

Create a virtual environment from the repository root:

```powershell
python -m venv .venv
```

Run a representative case:

```powershell
.\.venv\Scripts\python.exe -m smart_campus_agent run --case data/cases/dns_success.json
```

For an optional LLM experiment, put your key in the ignored local `.env` file (see `.env.example`) and run one case with:

```powershell
.\.venv\Scripts\python.exe -m smart_campus_agent run --case data/cases/dns_success.json --decision-mode llm --output results/llm_dns_success.json
```

The `.env` file provides `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_MODEL`, and `GOLEM_API_KEY`; the application loads it without an extra package. `--output` writes the complete run result as one valid JSON document. The trace records the model, prompt inputs, response, selected action, and latency, but never the API key. This mode sends simulated percepts and action descriptions to the configured server. Use only synthetic cases and a trusted network. It is not used by the deterministic `baseline` or `evaluate` commands below.

To run the 30-case LLM experiment suite, including eleven added cascading, DNS recovery, and action-budget scenarios, use this PowerShell loop from the repository root:

```powershell
$manifest = Get-Content data/cases/llm_cases.json -Raw | ConvertFrom-Json

foreach ($casePath in $manifest.cases) {
  $caseName = [System.IO.Path]::GetFileNameWithoutExtension($casePath)
  & .\.venv\Scripts\python.exe -m smart_campus_agent run `
    --case $casePath `
    --decision-mode llm `
    --output "results/llm_extended/$caseName.json"
}
```

Each run writes a separate JSON trace under `results/llm_extended/`. The LLM and deterministic manifests cover the same 30 scenarios. The deterministic evaluation uses UCS; this loop selects actions with the configured LLM.

Run the deterministic test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Run the retained final evaluation and the three-case paired comparison with U0-HW-11:

```powershell
.\.venv\Scripts\python.exe -m smart_campus_agent evaluate --cases data/cases/final_evaluation.json --output results/final_evaluation.json --summary results/final_evaluation_summary.json --compare results/u0_baseline.json
```

The manifest contains 30 environment cases, including the retained 19-case set, four additional cascade and DNS recovery scenarios, and seven recovery-budget scenarios. The JSON array retains every case's exact input, raw result, and complete trace. `results/final_evaluation_repeatability.json` records byte-identical hashes from two consecutive runs with the same command. Representative traces are also available in the JSON results.

## Final evaluation results

Run date: December 2, 2026. The final set contains 30 cases: 17 with a reachable success objective and 13 configured for recovery failure, unsupported input, or an action-limit outcome. The set includes success exactly at an action limit and a DNS fallback that succeeds on its final permitted action. The evaluator matched the expected diagnosis and terminal verification on all 30 cases.

| Case | First diagnosis | Terminal status | Goal met | Actions | Cost |
|---|---|---|---:|---|---:|
| DNS success | DNS | `success` | Yes | `repair_dns` | 1 |
| Wi-Fi success | Wi-Fi | `success` | Yes | `reconnect_wifi` | 1 |
| DHCP success | DHCP/IP | `success` | Yes | `renew_dhcp` | 1 |
| Gateway success | Gateway | `success` | Yes | `restore_gateway` | 2 |
| Internet success | Internet | `success` | Yes | `restore_internet` | 4 |
| DNS alternate recovery | DNS | `success` | Yes | `repair_dns`, `switch_dns_server` | 3 |
| Wi-Fi recovery fallback | Wi-Fi | `success` | Yes | `reconnect_wifi`, `reset_network_stack` | 6 |
| DHCP recovery fallback | DHCP/IP | `success` | Yes | `renew_dhcp`, `reset_network_stack` | 6 |
| Gateway recovery fallback | Gateway | `success` | Yes | `restore_gateway`, `reset_network_stack` | 7 |
| Wi-Fi, all recovery failed | Wi-Fi | `recovery_failed` | No | `reconnect_wifi`, `reset_network_stack` | 6 |
| DHCP/IP, all recovery failed | DHCP/IP | `recovery_failed` | No | `renew_dhcp`, `reset_network_stack` | 6 |
| Gateway, all recovery failed | Gateway | `recovery_failed` | No | `restore_gateway`, `reset_network_stack` | 7 |
| DNS, all recovery failed | DNS | `recovery_failed` | No | `repair_dns`, `switch_dns_server`, `reset_network_stack` | 8 |
| Internet recovery failed | Internet | `recovery_failed` | No | `restore_internet` | 4 |
| Internet at one-action limit | Internet | `success` | Yes | `restore_internet` | 4 |
| Wi-Fi then DHCP revealed | Wi-Fi | `success` | Yes | `reconnect_wifi`, `renew_dhcp` | 2 |
| Simultaneous visible faults | Multiple faults | `unsupported_multiple_faults` | No | None | 0 |
| Wi-Fi plus DHCP, one-action budget | Wi-Fi | `action_limit` | No | `reconnect_wifi` | 1 |
| Empty task | Invalid input | `unsupported_input` | No | None | 0 |
| Wi-Fi, DHCP, then gateway revealed | Wi-Fi | `success` | Yes | `reconnect_wifi`, `renew_dhcp`, `restore_gateway` | 4 |
| Gateway then DNS revealed | Gateway | `success` | Yes | `restore_gateway`, `repair_dns` | 3 |
| Gateway then Internet revealed | Gateway | `success` | Yes | `restore_gateway`, `restore_internet` | 6 |
| DNS action failure recovery | DNS | `success` | Yes | `repair_dns` | 1 |
| Wi-Fi recovery at action limit | Wi-Fi | `action_limit` | No | `reconnect_wifi` | 1 |
| DHCP recovery at action limit | DHCP/IP | `action_limit` | No | `renew_dhcp` | 1 |
| Gateway recovery at action limit | Gateway | `action_limit` | No | `restore_gateway` | 2 |
| DNS recovery at action limit | DNS | `action_limit` | No | `repair_dns` | 1 |
| Internet recovery at action limit | Internet | `action_limit` | No | `restore_internet` | 4 |
| Wi-Fi/DHCP cascade with reset fallback | Wi-Fi | `success` | Yes | `reconnect_wifi`, `renew_dhcp`, `reset_network_stack` | 7 |
| DNS fallback at exact action limit | DNS | `success` | Yes | `repair_dns`, `switch_dns_server` | 3 |

### Measures

| Measure | Result | Definition and direction |
|---|---:|---|
| Diagnostic accuracy | 30/30 = 100% | Correct first diagnosis or expected boundary label / all cases; higher is better. |
| Verified task success | 17/30 = 56.7% | Goals reached and verified / all evaluation cases, including intentionally blocked and unsupported cases; higher is better. |
| Success on cases configured to be solvable | 17/17 = 100% | Verified goals reached / cases whose expected outcome is success; higher is better. |
| Valid action rate | 45/45 = 100% | Permitted executed actions / executed actions; higher is better. |
| Action effectiveness | 24/45 = 53.3% | Actions that changed simulator state / executed actions; higher is better. Twenty-one attempts were deliberately configured to fail. |
| Mean action cost | 102/30 = 3.40 | Total synthetic cost / all cases, including zero-action cases; lower is better when success is maintained. |
| Verification accuracy | 30/30 = 100% | Simulator verification agrees with expected outcome / cases; higher is better. |
| Mean actions and UCS expansions | 45/30 = 1.50 each | Counts per case; lower indicates less work for comparable tasks. |

The project-definition targets were diagnostic accuracy >=90%, resolution success >=85%, valid action rate >=95%, and verification accuracy >=95%. The final sample meets the diagnosis, valid-action, and verification targets, but does not meet the all-case resolution target. The result is scoped to this deterministic simulator and its configured inputs.

The 22 single-fault cases include four each for Wi-Fi, DHCP/IP, gateway, and Internet, plus six DNS scenarios. The other eight cases cover five cascading recoveries, simultaneous visible faults, a Wi-Fi/DHCP action limit, and empty task input.

| Single-fault category | Goal met | Mean synthetic cost per case | Effectful actions |
|---|---:|---:|---:|
| Wi-Fi | 2/4 | 3.50 | 2/6 = 33.3% |
| DHCP/IP | 2/4 | 3.50 | 2/6 = 33.3% |
| Gateway | 2/4 | 4.50 | 2/6 = 33.3% |
| DNS | 4/6 | 2.83 | 4/10 = 40.0% |
| Internet | 2/4 | 4.00 | 2/4 = 50.0% |

### Baseline comparison

Three final cases preserve exactly the U0-HW-11 task text, initial state, injected failures, and action budget. Across those paired cases, resolution success changed from 1/3 (33.3%) to 2/3 (66.7%), action effectiveness from 1/3 to 2/3, and mean cost from 2.33 to 1.33 per case (-42.9%). The difference comes from `switch_dns_server`, added after both previous DNS recovery attempts failed. This small paired sample provides limited evidence relative to the broader 30-case set.

For English-only consistency, the human-readable diagnosis messages in the archived U0 baseline traces were translated. Their case inputs, actions, environment states, terminal outcomes, and numerical measurements were preserved.

## Representative traces

- **Successful cascading recovery:** The first Wi-Fi percept is false, so downstream checks are `null`. The agent reconnects Wi-Fi at cost 1, observes `valid_ip=false`, diagnoses DHCP/IP, renews DHCP at cost 1, and verifies all five checks. Total cost: 2.
- **Three-stage cascading recovery:** The agent reconnects Wi-Fi, renews DHCP, then restores the gateway as each upstream repair reveals the next fault. All five checks pass at total cost 4.
- **Successful DNS fallback:** `repair_dns` is attempted at cost 1 but the injected failure leaves DNS false. The agent observes again, UCS selects `switch_dns_server` at cost 2, and verification succeeds. Total cost: 3.
- **Unsuccessful DNS recovery:** The simulator rejects `repair_dns`, `switch_dns_server`, and `reset_network_stack`. All three are valid but ineffective; the agent stops as `recovery_failed` at cost 8 and verification remains false.
- **Unsupported simultaneous faults:** DNS and Internet tests are both false while gateway is reachable. The logic returns `multiple_faults`, takes no action, and ends as `unsupported_multiple_faults`.

All execution data is retained in `results/final_evaluation.json`. `results/u0_baseline.json` preserves the original baseline. `results/final_evaluation_summary.json` contains measures and the paired comparison.

## Limitations, risks, and final recommendation

The simulator has five fault facts, fixed costs, fixed recovery effects, and deterministic injected failures. It does not model real network timing, device variations, authentication, security policy, or campus infrastructure. A 30-case simulated sample cannot establish real-world reliability. Simultaneously visible faults remain unsupported. In addition, the agent's success depends on the available action catalogue and the simulator's assumptions.

**Recommendation: `revise` before student-facing deployment.** The evidence supports continued use as an offline coursework demonstration: diagnosis is correct in 30/30 cases, valid actions in 45/45, and all 17 cases configured to be solvable reached the goal. The evidence does not support live deployment: all-case task success is 17/30, action effectiveness is reduced by 21 injected failures, simultaneous visible faults are unsupported, and no real network or device has been tested. Campus IT should not enable live actions or recommend this agent to students until representative campus cases, safe approved actions, multi-fault behavior, and real-environment validation have been added and evaluated. Until then, keep it in the offline simulator.

## Repository evidence

- Final inputs: `data/cases/final_evaluation.json` and the 30 referenced JSON files.
- Raw results and traces: `results/final_evaluation.json`.
- Metrics and baseline comparison: `results/final_evaluation_summary.json`.
- Repeatability hashes: `results/final_evaluation_repeatability.json`.
- Deterministic tests: `tests/`.
- Initial U0-HW-11 result: `results/u0_baseline.json`.

Repository: https://github.com/Shinobita123/smart-campus-IT-agent
