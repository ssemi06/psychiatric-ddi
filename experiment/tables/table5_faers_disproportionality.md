# Table 5. openFDA FAERS disproportionality and stress tests

**Primary metric (fixed): class-restricted ROR [95% CI] + all-reports ROR [95% CI] + absolute reporting rates f11/f10/f01/f00.** The absolute reporting rates are shown for the class-restricted universe, which is the one the Omega validation below licenses.

## 5a. Primary metric

| pair | adverse_event | neg_control | class-restricted ROR [95% CI] | all-reports ROR [95% CI] | f11 (both drugs) | f10 (A only) | f01 (B only) | f00 (neither) | Omega025 (class-restr.) | Omega025 (all reports) |
|---|---|---|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | respiratory depression | False | 1.379 [0.966, 1.969] | 14.346 [10.329, 19.926] | 0.9086% | 0.9607% | 0.3690% | 0.6474% | -0.679 | -1.172 |
| FENTANYL + BUPRENORPHINE | rash | True | 0.256 [0.191, 0.344] | 0.33 [0.246, 0.442] | 1.3189% | 2.3439% | 6.5194% | 5.6243% | -2.788 | -2.836 |
| METHADONE + FLUOXETINE | serotonin syndrome | False | 1.42 [0.197, 10.257] | 15.8 [10.043, 24.856] | 1.6393% | 1.5873% | 1.6372% | 1.1148% | -4.033 | -1.517 |
| METHADONE + FLUOXETINE | rash | True | 1.046 [0.255, 4.284] | 0.754 [0.531, 1.071] | 3.2787% | 0.5291% | 2.3616% | 3.2342% | -2.577 | -0.983 |
| FENTANYL + LORAZEPAM | respiratory depression | False | 0.795 [0.56, 1.128] | 9.441 [6.801, 13.107] | 0.5294% | 0.9865% | 0.4339% | 0.5554% | -1.477 | -1.835 |
| FENTANYL + LORAZEPAM | rash | True | 0.615 [0.531, 0.712] | 0.983 [0.854, 1.132] | 3.1100% | 2.2576% | 9.3390% | 5.7217% | -1.825 | -0.696 |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | False | not estimable (0 co-exposed reports) | not estimable (0 co-exposed reports) | - | - | - | - | nan | -10.352 |
| PHENTERMINE + FLUVOXAMINE | rash | True | not estimable (0 co-exposed reports) | not estimable (0 co-exposed reports) | - | - | - | - | nan | -10.495 |

## 5b. Full four-cell counts and Noren Omega, per universe

| pair | adverse_event | universe | n11_tot | n111 | n10_tot | n101 | n01_tot | n011 | n00_tot | n001 | cell_partition_delta | g11 | expected_E111 | omega | omega_025 | omega_estimable | omega_invariants_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | respiratory depression | all reports | 4237 | 36 | 111863 | 1139 | 121453 | 424 | 20816606 | 11003 | 0 | 0.01308772 | 55.45 | -0.616 | -1.172 | True | True |
| FENTANYL + BUPRENORPHINE | respiratory depression | class-restricted | 3412 | 31 | 96804 | 930 | 92416 | 341 | 166366 | 1077 | 0 | 0.00960704 | 32.78 | -0.079 | -0.679 | True | True |
| FENTANYL + BUPRENORPHINE | rash | all reports | 4237 | 45 | 111863 | 2423 | 121453 | 6591 | 20816606 | 654424 | 0 | 0.05426791 | 229.93 | -2.34 | -2.836 | True | True |
| FENTANYL + BUPRENORPHINE | rash | class-restricted | 3412 | 45 | 96804 | 2269 | 92416 | 6025 | 166366 | 9357 | 0 | 0.06519434 | 222.44 | -2.293 | -2.788 | True | True |
| METHADONE + FLUOXETINE | serotonin syndrome | all reports | 1336 | 19 | 45159 | 297 | 132284 | 2452 | 20875380 | 16457 | 0 | 0.02412107 | 32.23 | -0.747 | -1.517 | True | True |
| METHADONE + FLUOXETINE | serotonin syndrome | class-restricted | 61 | 1 | 945 | 15 | 6902 | 113 | 81812 | 912 | 0 | 0.02104789 | 1.28 | -0.25 | -4.033 | True | True |
| METHADONE + FLUOXETINE | rash | all reports | 1336 | 32 | 45159 | 588 | 132284 | 3798 | 20875380 | 659065 | 0 | 0.0315714 | 42.18 | -0.393 | -0.983 | True | True |
| METHADONE + FLUOXETINE | rash | class-restricted | 61 | 2 | 945 | 5 | 6902 | 163 | 81812 | 2646 | 0 | 0.03234244 | 1.97 | 0.016 | -2.577 | True | True |
| FENTANYL + LORAZEPAM | respiratory depression | all reports | 6419 | 36 | 109681 | 1139 | 174355 | 684 | 20763704 | 10743 | 0 | 0.0137235 | 88.09 | -1.279 | -1.835 | True | True |
| FENTANYL + LORAZEPAM | respiratory depression | class-restricted | 6045 | 32 | 94171 | 929 | 15901 | 69 | 242881 | 1349 | 0 | 0.00986503 | 59.63 | -0.888 | -1.477 | True | True |
| FENTANYL + LORAZEPAM | rash | all reports | 6419 | 199 | 109681 | 2269 | 174355 | 7447 | 20763704 | 653568 | 0 | 0.04271171 | 274.17 | -0.461 | -0.696 | True | True |
| FENTANYL + LORAZEPAM | rash | class-restricted | 6045 | 188 | 94171 | 2126 | 15901 | 1485 | 242881 | 13897 | 0 | 0.09339035 | 564.54 | -1.584 | -1.825 | True | True |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | all reports | 2 | 0 | 13012 | 4 | 2438 | 12 | 21038707 | 12586 | 0 | 0.00492207 | 0.01 | -0.028 | -10.352 | True | True |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | class-restricted | 0 | 0 | 404 | 0 | 80 | 2 | 358514 | 2377 | 0 | nan | nan | nan | nan | False | None |
| PHENTERMINE + FLUVOXAMINE | rash | all reports | 2 | 0 | 13012 | 330 | 2438 | 62 | 21038707 | 663091 | 0 | 0.03151767 | 0.06 | -0.171 | -10.495 | True | True |
| PHENTERMINE + FLUVOXAMINE | rash | class-restricted | 0 | 0 | 404 | 14 | 80 | 3 | 358514 | 17679 | 0 | nan | nan | nan | nan | False | None |

## 5c. Omega negative-control validation

- Formula: Noren et al. 2008; g11 = 1 - 1/(max(r00,r10) + max(r00,r01) - r00 + 1) over the four mutually exclusive drug-exposure strata; E111 = g11 * n11_tot
- Status: **validated_both_universes**
- Invariants asserted on every row: g11 >= f00, g11 >= f10, g11 >= f01 (tol 1e-12), asserted on every computed row; rows passing = 14, rows not estimable = 2

| universe | rows | rows with Omega025 <= 0 | all pass | failing pairs |
|---|---:|---:|---|---|
| all reports | 4 | 4 | YES | - |
| class-restricted | 3 | 3 | YES | - |

The rash negative control (Omega025 <= 0) passes on 4/4 estimable pairs in the all reports universe; 3/3 estimable pairs in the class-restricted universe. The class-restricted column is the licensed comparison: in the all-reports universe the control is contaminated by indication and co-reporting channelling, so Omega there is read only alongside its class-restricted value. A pair with no co-exposed reports in a universe has no estimable Omega there and is excluded from that universe's denominator rather than counted as a pass.

Negative control = `rash`. The comparable-universe restriction re-runs each contingency table inside the relevant pharmacologic class. Rows with `estimable = False` have zero co-exposed reports of the event, so no ROR is defined and none is reported; Omega is still defined there because its expectation is built from the single-drug strata, and those rows are marked by `omega_estimable`.