"""Procurement rule evaluation framework.

This module defines a small set of dataclasses to capture procurement-related
facts about a contract and provides a stubbed evaluator function.

The evaluator currently always returns "no violation" (False), but the shapes
are designed so you can add rule checks incrementally without changing inputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional, Sequence, Tuple


@dataclass(frozen=True)
class Entity:
    """An organization or person involved in contracting."""

    entity_id: str
    name: str


@dataclass(frozen=True)
class DatedEvent:
    """A dated event; supports multiple dates by storing multiple instances."""

    occurred_on: date


@dataclass(frozen=True)
class BidSolicitation(DatedEvent):
    """An event where bids were solicited for a contract."""


@dataclass(frozen=True)
class TreasuryBoardApproval(DatedEvent):
    """An event where Treasury Board approval was received for a contract."""


@dataclass
class ContractFacts:
    """All facts needed to evaluate whether a contract violates procurement rules."""

    # Parties / classification
    contracting_authority: Entity
    is_contracting_authority_crown_corporation: bool

    # Key dates & amounts
    entered_into_on: date
    estimated_expenditure: float

    # Process facts
    is_competitive: bool
    bid_solicitations: Sequence[BidSolicitation] = field(default_factory=tuple)

    # Exceptions / justifications
    delay_from_soliciting_bids_injurious_to_public: Optional[bool] = None
    not_in_public_interest_to_solicit_bids: Optional[bool] = None
    only_one_person_can_perform: Optional[bool] = None

    # Approvals
    treasury_board_approvals: Sequence[TreasuryBoardApproval] = field(default_factory=tuple)


ViolationResult = Tuple[bool, str]


def check_procurement_violation(facts: ContractFacts) -> ViolationResult:
    """Return (violated, explanation).

    For now, this is a stub that always returns "no violation".

    Future implementation sketch (intentionally not implemented yet):
    - Determine governing rule set based on contracting authority classification.
    - Evaluate whether competitive process was required based on thresholds.
    - Evaluate whether bid solicitation occurred with required timing.
    - Evaluate whether exceptions apply (urgency/public interest/sole source).
    - Evaluate whether Treasury Board approval was required/obtained.
    """

    # Rule (Blawx-derived): For National Defence, non-competitive contracts over
    # 200,000 require Treasury Board approval *before* the contract is entered into.
    # If not approved beforehand, the contract is in violation.
    if facts.contracting_authority.entity_id == "national_defence":
        noncompetitive_basic_contracting_limit = 200_000.0
        if (not facts.is_competitive) and (facts.estimated_expenditure > noncompetitive_basic_contracting_limit):
            approved_before_entered_into = any(
                approval.occurred_on <= facts.entered_into_on
                for approval in facts.treasury_board_approvals
            )
            if not approved_before_entered_into:
                return (
                    True,
                    "Contracting violation (DMP 4.6.1.1): National Defence non-competitive contracts "
                    "over 200000 require Treasury Board approval before the contract is entered into.",
                )

    return (False, "No procurement violation detected.")
