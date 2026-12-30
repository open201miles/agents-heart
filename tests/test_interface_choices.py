"""An interface choice names a revision, never a display name or a permission."""

from dataclasses import FrozenInstanceError, replace

import pytest

from agents_heart import AssignmentDenied
from agents_heart.interfaces import InterfaceChoice, resolve_interface_choice


def choice():
    return InterfaceChoice(
        module_id="connectors",
        module_commit="a" * 40,
        interface_id="telegram_inbox",
        owner_id="b" * 32,
        consent_digest="c" * 64,
        agent_id="system-blueprint-7",
        profile_version=3,
        role_version=12,
        role_digest="d" * 64,
    )


def test_confirmed_choice_is_stable_across_restarts_and_list_order():
    current = choice()
    other = replace(current, agent_id="system-blueprint-8")
    assert current.fingerprint == choice().fingerprint
    assert len(current.fingerprint) == 64
    actual = resolve_interface_choice([other, current], choice().fingerprint, confirmed=True)
    assert actual is current
    assert current.owner_id not in repr(current)
    assert current.consent_digest not in repr(current)
    with pytest.raises(FrozenInstanceError):
        current.agent_id = "other"


@pytest.mark.parametrize(
    ("key", "changed"),
    [
        ("module_id", "another"),
        ("module_commit", "9" * 40),
        ("interface_id", "another"),
        ("owner_id", "9" * 32),
        ("consent_digest", "9" * 64),
        ("agent_id", "system-blueprint-8"),
        ("profile_version", 4),
        ("role_version", 13),
        ("role_digest", "9" * 64),
    ],
)
def test_a_changed_origin_grant_or_revision_never_inherits_confirmation(key, changed):
    selected = choice()
    current = replace(selected, **{key: changed})
    with pytest.raises(AssignmentDenied, match="interface_choice_unavailable"):
        resolve_interface_choice([current], selected.fingerprint, confirmed=True)


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("module_id", "../m"),
        ("module_commit", "a" * 39),
        ("interface_id", "id:one"),
        ("owner_id", ""),
        ("owner_id", 5),
        ("consent_digest", "z" * 64),
        ("agent_id", "Displayed name"),
        ("profile_version", True),
        ("profile_version", 0),
        ("role_version", 9.0),
        ("role_version", -1),
        ("role_digest", "d" * 63),
    ],
)
def test_invalid_input_is_not_a_choice(key, bad):
    with pytest.raises(AssignmentDenied, match="invalid_interface_choice"):
        replace(choice(), **{key: bad})


@pytest.mark.parametrize("confirmation", [False, 1, "true", None])
def test_confirmation_is_explicit(confirmation):
    with pytest.raises(AssignmentDenied, match="interface_confirmation_required"):
        resolve_interface_choice([choice()], choice().fingerprint, confirmed=confirmation)


def test_no_selection_is_made_for_missing_ambiguous_or_malformed_data():
    selected = choice()
    for options in ([], [selected, choice()], [selected, None]):
        with pytest.raises(AssignmentDenied):
            resolve_interface_choice(options, selected.fingerprint, confirmed=True)
    for value in (None, {}, selected.fingerprint.upper(), selected.agent_id, selected):
        with pytest.raises(AssignmentDenied):
            resolve_interface_choice([selected], value, confirmed=True)
