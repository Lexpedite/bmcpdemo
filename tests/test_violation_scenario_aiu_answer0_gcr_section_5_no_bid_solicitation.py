from __future__ import annotations

from datetime import date

from hypothesis import given
from hypothesis import strategies as st

from procurement_framework import ContractFacts, Entity, check_procurement_violation


# Scenario source: Blawx question "Is there a violation with regard to a contract?"
# using fact scenario "All Inputs Unknown".
#
# Answer/Explanation: Contract A
# Summary (from the Blawx explanation):
# - GCR Section 5 applies (i.e., the contract is not exempt via FAA s41(2) carve-outs
#   like Crown corporations / CRA / Invest in Canada Hub)
# - There is no evidence bids were solicited before the contract was entered into
# - There is no evidence that any GCR Section 6 exception applies (urgency/public interest/sole-source)
# Therefore: a contracting violation exists with regard to the contract.


@st.composite
def contract_facts_gcr_s5_applies_but_no_bids_no_exceptions(draw) -> ContractFacts:
    entered_into_on = draw(
        st.dates(min_value=date(2000, 1, 1), max_value=date(2030, 12, 31))
    )

    # Pick an expenditure safely above the common "<= 40,000" non-bid exception threshold.
    estimated_expenditure = float(draw(st.integers(min_value=40_001, max_value=50_000_000)))

    contracting_authority_id = draw(
        st.sampled_from(
            [
                "transport_canada",
                "public_services_and_procurement_canada",
                "environment_canada",
                "fisheries_and_oceans_canada",
            ]
        )
    )

    return ContractFacts(
        contracting_authority=Entity(entity_id=contracting_authority_id, name="Some Department"),
        is_contracting_authority_crown_corporation=False,
        entered_into_on=entered_into_on,
        estimated_expenditure=estimated_expenditure,
        is_competitive=False,
        bid_solicitations=(),
        delay_from_soliciting_bids_injurious_to_public=False,
        not_in_public_interest_to_solicit_bids=False,
        only_one_person_can_perform=False,
        treasury_board_approvals=(),
    )


@given(contract_facts_gcr_s5_applies_but_no_bids_no_exceptions())
def test_violation_gcr_section_5_no_bid_solicitation(facts: ContractFacts) -> None:
    violated, explanation = check_procurement_violation(facts)

    # Intended future behavior (based on the Blawx reasoner explanation above):
    # this situation should be flagged as a contracting violation.
    assert violated is True
    assert explanation
