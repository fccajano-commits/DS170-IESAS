# IEBS-12 v3.0.0 — Data dictionary

All household microdata, shelter operating conditions and scenario perturbations are synthetic. Historical reports provide background and an aggregate mean family size; the localized cohort is hypothetical, not a historical reconstruction. The facilities are real public infrastructure but S002 and S003 are hypothetical receiving facilities, not verified designated shelters. The gym coordinate is the barangay hall proxy. The dataset is not for emergency deployment.

## Files and keys

| File | Grain / primary key | Purpose |
|---|---|---|
| community_profile.json | one locality | Census context, historical aggregate evacuation demand |
| households.csv | household_id | Master population; 12 rows |
| shelters.csv | shelter_id | Master facility records; 3 rows |
| origin_zones.csv | zone_id | Synthetic origin centroids and fixed group counts; 4 rows |
| distance_matrix.csv | household_id + shelter_id | 36 baseline geographic proxy distances |
| scenario_configurations.json | case_id | Controlled modifications to master input |
| registration_orders.json | seed | Canonical and 20 seeded complete permutations |
| IEBS-12_v3.json | case_id | Canonical machine-readable inputs for all solvers |
| expected_conditions_v3.json | case_id | Validation-only status matrices and structural bounds; no assignments or optimum labels |
| scenario_validation_summary.csv | case_id | Structural diagnostic counts and upper bounds |
| source_registry.csv | source_id | Sources, provenance, dates, limitations |

## Households

| Field | Type | Definition |
|---|---|---|
| household_id | str | H001–H012; fictitious persistent group identifier |
| size | positive int | Number of people; household cannot be split |
| origin_zone | str | Z01–Z04; foreign key to synthetic origin zone |
| requirement_profile | str | none, M, A, P, MA, MAP in this cohort; mutually exclusive profile (MP and AP are supported by the logical contract but not represented in these 12 groups) |
| requires_step_free_access | bool | Household declares mobility access requirement |
| requires_accessible_sanitation | bool | Household declares accessible sanitation requirement |
| requires_medical_power | bool | Household declares equipment-compatible powered support requirement |

M = mobility; A = accessible sanitation; P = medical power. Need flags are overlapping; the profile is a shorthand. A false flag means not declared, not absence of a disability.

## Shelters

| Field | Type | Definition |
|---|---|---|
| shelter_id | str | S001–S003 |
| name, facility_type | str | Real infrastructure identity and type |
| latitude, longitude | float | Mapped school points or hall proxy for S003; degrees WGS84-like geographic coordinates |
| coordinate_status | str | Mapped approximate point or explicitly assumed proxy |
| designation_status | str | Historical use documented or hypothetical receiving facility |
| source_ids | str | Semicolon-separated references to registry |
| assumed_net_usable_area_m2 | number | Hypothetical usable living area excluding service areas |
| space_standard_m2_per_person | number | 3.5; planning reference only |
| modeled_total_capacity | int | floor(area / space standard) |
| existing_occupancy | int | Hypothetical people already accommodated, distinct from the 41 new evacuees |
| capacity | nonnegative int | Remaining usable places = total minus occupancy if open, otherwise 0 |
| is_operational | bool | Declared availability in this synthetic snapshot |
| attribute_provenance | str | All operating features are assumptions, not audits |
| step_free_path | bool/null | Assumed usable step-free approach |
| accessible_entrance | bool/null | Assumed accessible entrance |
| has_accessible_toilet | bool/null | Assumed accessible toilet reachable from accommodation |
| water_available | bool/null | Assumed water for accessible sanitation, not comprehensive water supply |
| standby_power_operational | bool/null | Assumed working standby electricity |
| medical_power_compatible | bool/null | Assumed equipment power compatibility; not clinical assessment |
| health_station_operational | bool/null | Assumed functional health station |

In JSON, true/false/null mean assumed available, assumed unavailable, and unverified in the modeled scenario. Null is not false. Baseline CSV booleans use Python True/False text; JSON is canonical for allocation.

## Origin zones / distances

Each zone includes `zone_id`, `label`, `latitude`, `longitude`, `household_count`, `provenance`, `source_ids`. Coordinates and counts are synthetic; no official purok polygons or residential parcels were verified. Distances are Haversine straight-line estimates rounded to integer meters. The scenario IEBS-08 rounds those integers to the nearest 100 m (half up); ties arise at that resolution. Not road lengths, safety judgments or travel times. Route flags are assumed availability, not predictions.

## Scenario input

Top-level benchmark has `dataset_name`, `version`, `seed`, `data_source`, `community`, `units`, `core_case_ids`, `optional_case_ids`, `cases`. Each case has ID/name/category/description/data_source, `optional_extension` (always false), complete `households` and `shelters`, `distance_m[household_id][shelter_id]`, `route_open[household_id][shelter_id]`, and `distance_resolution_m`. Household order is explicit; IEBS-09 changes only the list order. Scenario configs use optional `remaining`, `features`, `blocked` (zone/shelter pairs), `distance_resolution_m`, `order_seed`, `replicate_seeds`. Materialized cases retain the old Stage 3 input schema with extra metadata; do not read fixture answers during solving.

## Eligibility contract

Mobility: path AND entrance. Sanitation: toilet AND water. Medical power: standby power AND compatibility; modeled medical support additionally requires a health station. Eligibility: open shelter AND open connection AND all declared needs satisfied. False dominates unknown, which dominates true; unknown required facts lead to unverified unless a required fact is false. Only eligible maps to 1. Capacity is separate; even statically eligible pairs may be impossible if group size exceeds available capacity. These are simplified policy-informed modeling rules, not verbatim statutory assignment rules or proof of RA 12076 compliance.

## Diagnostics (not solver results)

`remaining_capacity`: sum of available spaces across open shelters. `capacity_only_upper_bound`: min(demand, available spaces). `population_upper_bound`: further tightened by individual fit and all shelter-subset constraints; never presented as a proven optimum without a feasible allocation attaining it. For subset T, P <= demand - max(0, confined population - capacity(T)), where confined households have all initially individually fitting eligible destinations in T; empty T includes households with no options. The minimum over subsets is valid. `eligible_pairs`, `ineligible_pairs`, `unverified_pairs`: static compatibility status counts. `blocked_pairs`: number of false route flags. `households_without_eligible_shelter`: no statically eligible pairing. `households_without_individually_fitting_shelter`: no eligible shelter with enough initial space for that entire household. `households_with_equal_feasible_distances`: at least two initially fitting eligible destinations share an integer distance. None of these counts is an actual algorithmic coverage result.

## Objective

Maximize assigned persons P, then minimize integer person-meters D among maximum-coverage allocations. Unassigned groups contribute zero to both; never split a group, exceed capacity, or use an ineligible pair. Person-km = person-meters / 1000. Equal objective values need not imply equal assignments.
