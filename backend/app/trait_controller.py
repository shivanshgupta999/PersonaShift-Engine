"""
Dynamic Trait Controller
=========================

Collinear's TraitBasis (https://blog.collinear.ai/p/trait-basis) injects a
FIXED-intensity trait vector (e.g. impatience=0.7) into a simulated user for
the entire conversation. That's a big improvement over static/neutral test
users, but real humans don't hold a constant emotional level: a good agent
reply calms an impatient user down; a bad or wrong reply escalates them.

This module implements a *dynamic* version of that idea at the product layer
(no activation-space steering — this operates on trait scalars that feed
into the simulated user's prompt, which is the right altitude for a product
engineering role rather than an ML research role).

Each trait has an intensity alpha in [0.0, 1.0]. After every agent turn we:
  1. Score the agent's reply quality via the Verifier (0.0 bad -> 1.0 good)
  2. Move each trait's alpha toward its target based on that quality score
  3. Clamp to [0, 1] and apply decay toward a trait's baseline over time

This is intentionally simple, deterministic, and fully unit-testable --
that determinism is a feature: reproducible simulation runs are exactly
what Collinear's SimLab promises ("deterministic, resilient, at scale").
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Trait(str, Enum):
    IMPATIENCE = "impatience"
    SKEPTICISM = "skepticism"
    CONFUSION = "confusion"
    INCOHERENCE = "incoherence"


# How aggressively each trait escalates on a bad reply vs de-escalates on a
# good one. Tunable per-trait because e.g. confusion should fade slower than
# impatience spikes.
@dataclass(frozen=True)
class TraitDynamics:
    escalation_rate: float = 0.25   # added per bad turn
    deescalation_rate: float = 0.15  # subtracted per good turn
    baseline: float = 0.1            # trait never fully disappears
    passive_decay: float = 0.03      # slow pull toward baseline each turn


DEFAULT_DYNAMICS: dict[Trait, TraitDynamics] = {
    Trait.IMPATIENCE: TraitDynamics(escalation_rate=0.30, deescalation_rate=0.20, baseline=0.10),
    Trait.SKEPTICISM: TraitDynamics(escalation_rate=0.20, deescalation_rate=0.10, baseline=0.15),
    Trait.CONFUSION: TraitDynamics(escalation_rate=0.15, deescalation_rate=0.10, baseline=0.05),
    Trait.INCOHERENCE: TraitDynamics(escalation_rate=0.10, deescalation_rate=0.05, baseline=0.05),
}


@dataclass
class TraitState:
    """Current alpha (intensity) for every trait in a single conversation."""
    alphas: dict[Trait, float] = field(default_factory=lambda: {
        Trait.IMPATIENCE: 0.3,
        Trait.SKEPTICISM: 0.2,
        Trait.CONFUSION: 0.1,
        Trait.INCOHERENCE: 0.1,
    })

    def as_dict(self) -> dict[str, float]:
        return {t.value: round(a, 3) for t, a in self.alphas.items()}


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def update_traits(
    state: TraitState,
    reply_quality: float,
    dynamics: dict[Trait, TraitDynamics] = DEFAULT_DYNAMICS,
) -> TraitState:
    """
    Update every trait's alpha given how well the agent's last reply
    addressed the user, on a 0.0 (unhelpful/wrong) - 1.0 (fully resolved) scale.

    Good reply (quality high)  -> traits decay toward baseline (user calms down)
    Bad reply (quality low)    -> traits escalate (user gets more frustrated)
    """
    new_alphas: dict[Trait, float] = {}
    for trait, alpha in state.alphas.items():
        d = dynamics[trait]

        # quality=1.0 -> fully de-escalate; quality=0.0 -> fully escalate;
        # quality=0.5 is neutral (passive decay only)
        delta = (0.5 - reply_quality) * 2  # in [-1, 1]
        if delta > 0:
            change = delta * d.escalation_rate
        else:
            change = delta * d.deescalation_rate

        pulled = alpha + change
        # passive pull toward baseline every turn regardless of quality
        pulled += (d.baseline - pulled) * d.passive_decay

        new_alphas[trait] = _clamp(pulled)

    return TraitState(alphas=new_alphas)


def dominant_trait(state: TraitState) -> tuple[Trait, float]:
    """Return whichever trait currently has the highest alpha -- used to
    pick the tone of the simulated user's next message."""
    trait, alpha = max(state.alphas.items(), key=lambda kv: kv[1])
    return trait, alpha
