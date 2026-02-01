from __future__ import annotations

from datetime import date, timedelta

from hypothesis import strategies as st

from procurement_framework import (
    BidSolicitation,
    ContractFacts,
    Entity,
    TreasuryBoardApproval,
)


def _optional_bool() -> st.SearchStrategy[bool | None]:
    return st.one_of(st.none(), st.booleans())


def _entered_into_on() -> st.SearchStrategy[date]:
    return st.dates(min_value=date(2000, 1, 1), max_value=date(2030, 12, 31))


def _entity_id() -> st.SearchStrategy[str]:
    # Bias toward known IDs while still allowing arbitrary new authorities.
    known = st.sampled_from(
        [
            "national_defence",
            "canada_revenue_agency",
            "invest_in_canada_hub",
            "transport_canada",
            "public_services_and_procurement_canada",
            "environment_canada",
            "fisheries_and_oceans_canada",
        ]
    )
    arbitrary = st.text(
        alphabet=st.characters(min_codepoint=97, max_codepoint=122),
        min_size=3,
        max_size=30,
    )
    return st.one_of(known, arbitrary)


def _tb_approvals_around(entered_into_on: date) -> st.SearchStrategy[tuple[TreasuryBoardApproval, ...]]:
    return st.lists(
        st.integers(min_value=-3650, max_value=3650).map(
            lambda days: TreasuryBoardApproval(occurred_on=entered_into_on + timedelta(days=days))
        ),
        min_size=0,
        max_size=3,
    ).map(tuple)


def _bid_solicitations_around(entered_into_on: date) -> st.SearchStrategy[tuple[BidSolicitation, ...]]:
    return st.lists(
        st.integers(min_value=-3650, max_value=3650).map(
            lambda days: BidSolicitation(occurred_on=entered_into_on + timedelta(days=days))
        ),
        min_size=0,
        max_size=3,
    ).map(tuple)


@st.composite
def any_contract_facts(draw) -> ContractFacts:
    """Generate arbitrary ContractFacts ("all inputs")."""

    entered_into_on = draw(_entered_into_on())
    contracting_authority_id = draw(_entity_id())
    contracting_authority = Entity(entity_id=contracting_authority_id, name="Some Entity")

    estimated_expenditure = float(draw(st.integers(min_value=0, max_value=200_000_000)))
    is_competitive = draw(st.booleans())

    bid_solicitations = draw(_bid_solicitations_around(entered_into_on))
    treasury_board_approvals = draw(_tb_approvals_around(entered_into_on))

    return ContractFacts(
        contracting_authority=contracting_authority,
        is_contracting_authority_crown_corporation=draw(st.booleans()),
        entered_into_on=entered_into_on,
        estimated_expenditure=estimated_expenditure,
        is_competitive=is_competitive,
        bid_solicitations=bid_solicitations,
        delay_from_soliciting_bids_injurious_to_public=draw(_optional_bool()),
        not_in_public_interest_to_solicit_bids=draw(_optional_bool()),
        only_one_person_can_perform=draw(_optional_bool()),
        treasury_board_approvals=treasury_board_approvals,
    )


@st.composite
def known_scenario_contract_facts(draw) -> ContractFacts:
    """Generate examples biased toward the known Blawx-derived scenario buckets."""

    entered_into_on = draw(_entered_into_on())
    delay_injurious = draw(_optional_bool())
    not_in_public_interest = draw(_optional_bool())
    sole_source = draw(_optional_bool())

    scenario_id = draw(
        st.sampled_from(
            [
                "scenario_1_tb_approval_required",
                "aiu_answer0_gcr_section_5_no_bid_solicitation",
                "aiu_answer1_dmp_4611_competitive_over_limit_tb_required",
                "aiu_answer2_dmp_4611_cra_competitive_over_limit_tb_required",
                "aiu_answer3_dmp_4611_iich_competitive_over_limit_tb_required",
                "aiu_answer4_dmp_4611_nd_competitive_over_3750000_tb_required",
                "aiu_answer5_dmp_4611_other_entity_competitive_over_limit_tb_required",
                "aiu_answer6_dmp_4611_nd_competitive_over_3750000_tb_required",
                "aiu_answer7_dmp_4611_nd_noncompetitive_over_375000_tb_required",
                "aiu_answer8_dmp_4611_cra_noncompetitive_over_200000_tb_required",
                "aiu_answer9_dmp_4611_iich_noncompetitive_over_200000_tb_required",
                "aiu_answer10_dmp_4611_nd_noncompetitive_over_200000_tb_required",
                "aiu_answer11_dmp_4611_other_entity_noncompetitive_over_200000_tb_required",
                "aiu_answer12_dmp_4611_nd_noncompetitive_over_200000_tb_required_2",
            ]
        )
    )

    if scenario_id == "scenario_1_tb_approval_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="national_defence", name="National Defence"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=200_001, max_value=50_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer0_gcr_section_5_no_bid_solicitation":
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
            estimated_expenditure=float(draw(st.integers(min_value=40_001, max_value=50_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=False,
            not_in_public_interest_to_solicit_bids=False,
            only_one_person_can_perform=False,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer1_dmp_4611_competitive_over_limit_tb_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="national_defence", name="National Defence"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=7_500_001, max_value=100_000_000))),
            is_competitive=True,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer2_dmp_4611_cra_competitive_over_limit_tb_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="canada_revenue_agency", name="Canada Revenue Agency"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=3_750_001, max_value=100_000_000))),
            is_competitive=True,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer3_dmp_4611_iich_competitive_over_limit_tb_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="invest_in_canada_hub", name="Invest in Canada Hub"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=3_750_001, max_value=100_000_000))),
            is_competitive=True,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id in {
        "aiu_answer4_dmp_4611_nd_competitive_over_3750000_tb_required",
        "aiu_answer6_dmp_4611_nd_competitive_over_3750000_tb_required",
    }:
        return ContractFacts(
            contracting_authority=Entity(entity_id="national_defence", name="National Defence"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=3_750_001, max_value=100_000_000))),
            is_competitive=True,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer5_dmp_4611_other_entity_competitive_over_limit_tb_required":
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
            estimated_expenditure=float(draw(st.integers(min_value=3_750_001, max_value=100_000_000))),
            is_competitive=True,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer7_dmp_4611_nd_noncompetitive_over_375000_tb_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="national_defence", name="National Defence"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=375_001, max_value=100_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer8_dmp_4611_cra_noncompetitive_over_200000_tb_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="canada_revenue_agency", name="Canada Revenue Agency"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=200_001, max_value=100_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer9_dmp_4611_iich_noncompetitive_over_200000_tb_required":
        return ContractFacts(
            contracting_authority=Entity(entity_id="invest_in_canada_hub", name="Invest in Canada Hub"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=200_001, max_value=100_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id in {
        "aiu_answer10_dmp_4611_nd_noncompetitive_over_200000_tb_required",
        "aiu_answer12_dmp_4611_nd_noncompetitive_over_200000_tb_required_2",
    }:
        return ContractFacts(
            contracting_authority=Entity(entity_id="national_defence", name="National Defence"),
            is_contracting_authority_crown_corporation=False,
            entered_into_on=entered_into_on,
            estimated_expenditure=float(draw(st.integers(min_value=200_001, max_value=100_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    if scenario_id == "aiu_answer11_dmp_4611_other_entity_noncompetitive_over_200000_tb_required":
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
            estimated_expenditure=float(draw(st.integers(min_value=200_001, max_value=100_000_000))),
            is_competitive=False,
            bid_solicitations=(),
            delay_from_soliciting_bids_injurious_to_public=delay_injurious,
            not_in_public_interest_to_solicit_bids=not_in_public_interest,
            only_one_person_can_perform=sole_source,
            treasury_board_approvals=(),
        )

    raise AssertionError(f"Unhandled scenario_id: {scenario_id}")


def all_contract_facts() -> st.SearchStrategy[ContractFacts]:
    """Shared generator used by all property tests.

    Includes all possible ContractFacts via any_contract_facts(), but biases generation toward
    the known scenario buckets so implication-style properties are exercised frequently.
    """

    return st.one_of(any_contract_facts(), known_scenario_contract_facts())
