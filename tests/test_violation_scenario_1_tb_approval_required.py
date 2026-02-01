from __future__ import annotations

from hypothesis import given

from procurement_framework import ContractFacts, check_procurement_violation
from scenario_bucket import all_contract_facts


# Scenario source: Blawx question "Is there a violation with regard to a contract?"
# using fact scenario "All Inputs Unknown".
#
# First violation scenario (HumanTree summary):
# - By abduction: the contract exists and the contracting authority is national_defence
# - The contract is NOT competitive
# - The entity national_defence has a non-competitive basic contracting limit of 200000
# - The estimated expenditure is greater than 200000
# - There is no evidence of Treasury Board approval before the contract was entered into
# Therefore: a contracting violation exists (DMP Section 4.6 / 4.6.1 / 4.6.1.1).


@given(all_contract_facts())
def test_violation_noncompetitive_over_limit_without_tb_approval(facts: ContractFacts) -> None:
    violated, explanation = check_procurement_violation(facts)

    no_tb_approval_before_entered = not any(
        approval.occurred_on <= facts.entered_into_on
        for approval in facts.treasury_board_approvals
    )

    if (
        facts.contracting_authority.entity_id == "national_defence"
        and (not facts.is_competitive)
        and facts.estimated_expenditure > 200_000
        and no_tb_approval_before_entered
    ):
        assert violated is True
        assert explanation

    # Intended future behavior (based on the reasoner explanation above):
    # this situation should be flagged as a contracting violation.
    assert violated is True
    assert explanation
