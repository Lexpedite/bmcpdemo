from __future__ import annotations

from datetime import date

from hypothesis import given
from hypothesis import strategies as st

from procurement_framework import ContractFacts, Entity, check_procurement_violation


# Scenario source: Blawx question "Is there a violation with regard to a contract?"
# using fact scenario "All Inputs Unknown".
#
# Answer/Explanation: Contract A50
# Summary (from the Blawx explanation):
# - By abduction: the contract exists and the contracting authority is some entity
#   (not identified as CRA, Invest in Canada Hub, or National Defence)
# - The contract is NOT competitive
# - The contracting authority has a non-competitive basic contracting limit of 200,000
# - The estimated expenditure is greater than 200,000
# - There is no evidence of Treasury Board approval before the contract was entered into
# Therefore: a contracting violation exists (DMP 4.6.1.1).


@st.composite
def contract_facts_other_entity_noncompetitive_over_200000_without_tb_approval(
    draw,
) -> ContractFacts:
    entered_into_on = draw(
        st.dates(min_value=date(2000, 1, 1), max_value=date(2030, 12, 31))
    )
    estimated_expenditure = float(
        draw(st.integers(min_value=200_001, max_value=100_000_000))
    )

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

    # Keep the other exception-related fields unconstrained/unknown.
    delay_injurious = draw(st.one_of(st.none(), st.booleans()))
    not_in_public_interest = draw(st.one_of(st.none(), st.booleans()))
    sole_source = draw(st.one_of(st.none(), st.booleans()))

    return ContractFacts(
        contracting_authority=Entity(entity_id=contracting_authority_id, name="Some Department"),
        is_contracting_authority_crown_corporation=False,
        entered_into_on=entered_into_on,
        estimated_expenditure=estimated_expenditure,
        is_competitive=False,
        bid_solicitations=(),
        delay_from_soliciting_bids_injurious_to_public=delay_injurious,
        not_in_public_interest_to_solicit_bids=not_in_public_interest,
        only_one_person_can_perform=sole_source,
        treasury_board_approvals=(),
    )


@given(contract_facts_other_entity_noncompetitive_over_200000_without_tb_approval())
def test_violation_other_entity_noncompetitive_over_200000_without_tb_approval(
    facts: ContractFacts,
) -> None:
    violated, explanation = check_procurement_violation(facts)

    # Intended future behavior (based on the Blawx reasoner explanation above):
    # this situation should be flagged as a contracting violation.
    assert violated is True
    assert explanation
