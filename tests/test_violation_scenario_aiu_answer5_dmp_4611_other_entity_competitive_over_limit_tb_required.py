from __future__ import annotations

from hypothesis import given

from procurement_framework import ContractFacts, check_procurement_violation
from scenario_bucket import all_contract_facts


# Scenario source: Blawx question "Is there a violation with regard to a contract?"
# using fact scenario "All Inputs Unknown".
#
# Answer/Explanation: Contract H23
# Summary (from the Blawx explanation):
# - By abduction: the contract exists and the contracting authority is some entity
#   (not identified as CRA, Invest in Canada Hub, or National Defence)
# - The contract is competitive
# - The contracting authority has a competitive basic contracting limit of 3,750,000
# - The estimated expenditure is greater than 3,750,000
# - There is no evidence of Treasury Board approval before the contract was entered into
# Therefore: a contracting violation exists (DMP 4.6.1.1).


@given(all_contract_facts())
def test_violation_other_entity_competitive_over_limit_without_tb_approval(
    facts: ContractFacts,
) -> None:
    violated, explanation = check_procurement_violation(facts)

    no_tb_approval_before_entered = not any(
        approval.occurred_on <= facts.entered_into_on
        for approval in facts.treasury_board_approvals
    )

    if (
        facts.contracting_authority.entity_id
        in {
            "transport_canada",
            "public_services_and_procurement_canada",
            "environment_canada",
            "fisheries_and_oceans_canada",
        }
        and facts.is_competitive is True
        and facts.estimated_expenditure > 3_750_000
        and no_tb_approval_before_entered
    ):
        assert violated is True
        assert explanation
