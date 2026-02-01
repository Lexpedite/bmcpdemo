from __future__ import annotations

from hypothesis import given

from procurement_framework import ContractFacts, check_procurement_violation
from scenario_bucket import all_contract_facts


# Scenario source: Blawx question "Is there a violation with regard to a contract?"
# using fact scenario "All Inputs Unknown".
#
# Answer/Explanation: Contract Q36
# Summary (from the Blawx explanation):
# - By abduction: the contract exists and the contracting authority is canada_revenue_agency
# - The contract is NOT competitive
# - The entity canada_revenue_agency has a non-competitive basic contracting limit of 200,000
# - The estimated expenditure is greater than 200,000
# - There is no evidence of Treasury Board approval before the contract was entered into
# Therefore: a contracting violation exists (DMP 4.6.1.1).


@given(all_contract_facts())
def test_violation_cra_noncompetitive_over_200000_without_tb_approval(facts: ContractFacts) -> None:
    violated, explanation = check_procurement_violation(facts)

    no_tb_approval_before_entered = not any(
        approval.occurred_on <= facts.entered_into_on
        for approval in facts.treasury_board_approvals
    )

    if (
        facts.contracting_authority.entity_id == "canada_revenue_agency"
        and facts.is_competitive is False
        and facts.estimated_expenditure > 200_000
        and no_tb_approval_before_entered
    ):
        assert violated is True
        assert explanation
