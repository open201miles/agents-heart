"""Confirm one existing interface assignment without granting access to a service."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass

from agents_heart import AssignmentDenied

_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_COMMIT = re.compile(r"[0-9a-f]{40}")


@dataclass(frozen=True, repr=False, kw_only=True)
class InterfaceChoice:
    """A verified module, local consent and one device-owned, materialized role.

    The host supplies these values from live checks. Use only a digest for the scope of
    local consent. Credentials, account numbers and names do not belong in this record.
    """

    module_id: str
    module_commit: str
    interface_id: str
    owner_id: str
    consent_digest: str
    agent_id: str
    profile_version: int
    role_version: int
    role_digest: str

    def __post_init__(self) -> None:
        for value, pattern in (
            (self.module_id, _IDENTIFIER),
            (self.module_commit, _COMMIT),
            (self.interface_id, _IDENTIFIER),
            (self.owner_id, _IDENTIFIER),
            (self.consent_digest, _DIGEST),
            (self.agent_id, _IDENTIFIER),
            (self.role_digest, _DIGEST),
        ):
            if type(value) is not str or not pattern.fullmatch(value):
                raise AssignmentDenied("invalid_interface_choice")
        for version in (self.profile_version, self.role_version):
            if type(version) is not int or not 1 <= version <= 2**53 - 1:
                raise AssignmentDenied("invalid_interface_choice")

    @property
    def fingerprint(self) -> str:
        """Stable comparison value for a selection. This is not a credential."""
        data = (
            "agents-heart.interface-choice.v1",
            self.module_id, self.module_commit, self.interface_id,
            self.owner_id, self.consent_digest, self.agent_id,
            self.profile_version, self.role_version, self.role_digest,
        )
        return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def resolve_interface_choice(
    choices: Iterable[InterfaceChoice], selected: str, *, confirmed: bool
) -> InterfaceChoice:
    """Require one exact match among the choices verified for this owner and interface."""
    if confirmed is not True:
        raise AssignmentDenied("interface_confirmation_required")
    if type(selected) is not str or not _DIGEST.fullmatch(selected):
        raise AssignmentDenied("invalid_interface_choice")
    match = None
    for candidate in choices:
        if type(candidate) is not InterfaceChoice:
            raise AssignmentDenied("invalid_interface_choice")
        if candidate.fingerprint == selected:
            if match is not None:
                raise AssignmentDenied("interface_choice_unavailable")
            match = candidate
    if match is None:
        raise AssignmentDenied("interface_choice_unavailable")
    return match
