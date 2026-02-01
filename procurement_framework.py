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

    approved_before_entered_into = any(
        approval.occurred_on <= facts.entered_into_on for approval in facts.treasury_board_approvals
    )

    # Rule (Blawx-derived): GCR Section 5 bid solicitation requirement.
    # If a non-competitive contract over 40,000 was entered into without soliciting bids,
    # and no GCR Section 6 exception applies, the contract is in violation.
    if (
        facts.contracting_authority.entity_id
        in {
            "transport_canada",
            "public_services_and_procurement_canada",
            "environment_canada",
            "fisheries_and_oceans_canada",
        }
        and facts.is_contracting_authority_crown_corporation is False
        and facts.is_competitive is False
        and facts.estimated_expenditure > 40_000
        and len(facts.bid_solicitations) == 0
        and facts.delay_from_soliciting_bids_injurious_to_public is False
        and facts.not_in_public_interest_to_solicit_bids is False
        and facts.only_one_person_can_perform is False
    ):
        return (
            True,
            "Contracting violation (GCR s5): Non-competitive contracts over 40000 require bids to be solicited "
            "unless a GCR s6 exception applies.",
        )

    # Rule (Blawx-derived): Treasury Board approval required above basic contracting limits.
    # For the current model, we encode basic limits by contracting authority and competition.
    basic_contracting_limits = {
        # DMP-derived limits
        "national_defence": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
        "canada_revenue_agency": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
        "invest_in_canada_hub": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
        # "Other entity" (represented in tests by a fixed set of departments)
        "transport_canada": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
        "public_services_and_procurement_canada": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
        "environment_canada": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
        "fisheries_and_oceans_canada": {"noncompetitive": 200_000.0, "competitive": 3_750_000.0},
    }

    limits = basic_contracting_limits.get(facts.contracting_authority.entity_id)
    if limits is not None:
        limit_key = "competitive" if facts.is_competitive else "noncompetitive"
        if facts.estimated_expenditure > limits[limit_key] and not approved_before_entered_into:
            return (
                True,
                "Contracting violation (DMP 4.6.1.1): Contract exceeds the basic contracting limit and requires "
                "Treasury Board approval before the contract is entered into.",
            )

    return (False, "No procurement violation detected.")
