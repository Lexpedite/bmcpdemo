from __future__ import annotations

from hypothesis import given

from procurement_framework import ContractFacts, check_procurement_violation
from scenario_bucket import all_contract_facts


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


@given(all_contract_facts())
def test_violation_gcr_section_5_no_bid_solicitation(facts: ContractFacts) -> None:
    violated, explanation = check_procurement_violation(facts)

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
        assert violated is True
        assert explanation
