"""Gap triage — is a failure a broken task or a weak gate/candidate set?

``triage`` compares the best achievable accuracy with a reference score and a
shuffled-label baseline:

* ``broken_task``     — nothing explains the labels (≈ chance = labels bad)
* ``missing_primitive`` — useful signal exists but no candidate reaches 0.85
* ``gate_too_strict`` — the reference reaches 0.85+, so the candidate set is
  missing a variant (the actionable fix is synthesis, not a new modality)
"""


def triage(best_ref, shuffled, chance, gate=0.85):
    if best_ref <= max(chance + 0.08, shuffled + 0.08):
        return "broken_task"
    if best_ref < gate:
        return "missing_primitive"
    return "gate_too_strict"


def triage_evidence(best_ref, shuffled, chance):
    return {"best_ref": round(best_ref, 3), "shuffled": round(shuffled, 3),
            "chance": round(chance, 3)}
