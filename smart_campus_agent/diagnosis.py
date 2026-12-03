from dataclasses import dataclass


@dataclass(frozen=True)
class Diagnosis:
    status: str
    fault: str | None
    explanation: str
    evidence: dict[str, bool | None]


RULES = [
    (
        "wifi",
        {"wifi_connected": False},
        "The device is not connected to Wi-Fi.",
    ),
    (
        "dhcp_ip",
        {"wifi_connected": True, "valid_ip": False},
        "The device has not received a valid IP configuration.",
    ),
    (
        "gateway",
        {
            "wifi_connected": True,
            "valid_ip": True,
            "gateway_reachable": False,
        },
        "The gateway cannot be reached.",
    ),
    (
        "dns",
        {
            "wifi_connected": True,
            "valid_ip": True,
            "gateway_reachable": True,
            "dns_working": False,
        },
        "DNS cannot resolve the domain name.",
    ),
    (
        "internet",
        {
            "wifi_connected": True,
            "valid_ip": True,
            "gateway_reachable": True,
            "internet_available": False,
        },
        "There is no Internet connection.",
    ),
]

PERCEPT_KEYS = {
    "wifi_connected",
    "valid_ip",
    "gateway_reachable",
    "dns_working",
    "internet_available",
}


def diagnose(percepts: dict[str, bool | None]) -> Diagnosis:
    if not isinstance(percepts, dict):
        return Diagnosis("invalid_input", None, "Percepts must be a dictionary.", {})

    if set(percepts) != PERCEPT_KEYS:
        return Diagnosis(
            "invalid_input",
            None,
            "Percepts are missing required fields or contain unsupported fields.",
            dict(percepts),
        )

    if any(value is not None and not isinstance(value, bool)
           for value in percepts.values()):
        return Diagnosis(
            "invalid_input",
            None,
            "Percept values must be True, False, or None.",
            dict(percepts),
        )

    matches = [
        (fault, conditions, explanation)
        for fault, conditions, explanation in RULES
        if all(percepts.get(key) is value for key, value in conditions.items())
    ]

    if len(matches) > 1:
        return Diagnosis(
            "multiple_faults",
            None,
            "Multiple faults are indicated at the same time; this case requires explicit handling.",
            dict(percepts),
        )

    if len(matches) == 1:
        fault, conditions, explanation = matches[0]
        evidence = {key: percepts[key] for key in conditions}
        return Diagnosis("diagnosed", fault, explanation, evidence)

    if all(value is True for value in percepts.values()):
        return Diagnosis(
            "healthy",
            None,
            "All checks passed; no network fault was detected.",
            dict(percepts),
        )

    return Diagnosis(
        "inconclusive",
        None,
        "There is not enough information to diagnose a supported fault.",
        dict(percepts),
    )
