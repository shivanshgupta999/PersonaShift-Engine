from app.trait_controller import Trait, TraitState, update_traits, dominant_trait


def test_bad_reply_escalates_impatience():
    state = TraitState(alphas={Trait.IMPATIENCE: 0.3, Trait.SKEPTICISM: 0.2,
                                Trait.CONFUSION: 0.1, Trait.INCOHERENCE: 0.1})
    new_state = update_traits(state, reply_quality=0.0)
    assert new_state.alphas[Trait.IMPATIENCE] > state.alphas[Trait.IMPATIENCE]


def test_good_reply_deescalates_impatience():
    state = TraitState(alphas={Trait.IMPATIENCE: 0.6, Trait.SKEPTICISM: 0.2,
                                Trait.CONFUSION: 0.1, Trait.INCOHERENCE: 0.1})
    new_state = update_traits(state, reply_quality=1.0)
    assert new_state.alphas[Trait.IMPATIENCE] < state.alphas[Trait.IMPATIENCE]


def test_alpha_never_exceeds_bounds():
    state = TraitState(alphas={Trait.IMPATIENCE: 0.95, Trait.SKEPTICISM: 0.95,
                                Trait.CONFUSION: 0.95, Trait.INCOHERENCE: 0.95})
    for _ in range(50):
        state = update_traits(state, reply_quality=0.0)
    assert all(0.0 <= a <= 1.0 for a in state.alphas.values())


def test_alpha_never_goes_negative():
    state = TraitState(alphas={Trait.IMPATIENCE: 0.05, Trait.SKEPTICISM: 0.05,
                                Trait.CONFUSION: 0.05, Trait.INCOHERENCE: 0.05})
    for _ in range(50):
        state = update_traits(state, reply_quality=1.0)
    assert all(a >= 0.0 for a in state.alphas.values())


def test_repeated_good_replies_trend_toward_baseline():
    """A consistently helpful agent should calm the user down over time,
    not just for a single turn -- this is the core claim of the project."""
    state = TraitState(alphas={Trait.IMPATIENCE: 0.9, Trait.SKEPTICISM: 0.2,
                                Trait.CONFUSION: 0.1, Trait.INCOHERENCE: 0.1})
    trajectory = [state.alphas[Trait.IMPATIENCE]]
    for _ in range(10):
        state = update_traits(state, reply_quality=1.0)
        trajectory.append(state.alphas[Trait.IMPATIENCE])

    assert trajectory[-1] < trajectory[0]
    # monotonic non-increasing trend (allowing float noise) proves de-escalation
    assert all(trajectory[i + 1] <= trajectory[i] + 1e-9 for i in range(len(trajectory) - 1))


def test_neutral_quality_only_applies_passive_decay():
    state = TraitState(alphas={Trait.IMPATIENCE: 0.3, Trait.SKEPTICISM: 0.3,
                                Trait.CONFUSION: 0.3, Trait.INCOHERENCE: 0.3})
    new_state = update_traits(state, reply_quality=0.5)
    for trait in Trait:
        # small movement only, from passive decay toward baseline
        assert abs(new_state.alphas[trait] - state.alphas[trait]) < 0.05


def test_dominant_trait_picks_highest_alpha():
    state = TraitState(alphas={Trait.IMPATIENCE: 0.8, Trait.SKEPTICISM: 0.2,
                                Trait.CONFUSION: 0.1, Trait.INCOHERENCE: 0.1})
    trait, alpha = dominant_trait(state)
    assert trait == Trait.IMPATIENCE
    assert alpha == 0.8
