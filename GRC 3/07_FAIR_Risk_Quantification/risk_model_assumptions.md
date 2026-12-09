# FAIR-Style Monte Carlo Risk Model – Assumptions



## 1. Purpose



This document defines the assumptions used to quantify five risks identified from the GRC vendor risk register and BCDR audit evidence.



The model estimates annual financial losses using a FAIR-style approach. It is intended for project risk analysis and demonstration, not as a substitute for actuarial analysis or verified historical loss data.



## 2. Evidence sources



1. `01_TPRM_Engine/vendor_risk_register.csv`

2. `04_Validation_Evidence/BCDR_Backup_Audit_20261201_065632.csv`



## 3. Selected risks



| Risk ID | Risk description | Source evidence |

|---|---|---|

| R01 | Sensitive-data exposure due to missing encryption at rest | DataBridge critical override |

| R02 | Cross-border personal-data exposure due to missing transfer safeguards and encryption in transit | DataBridge critical override; missing DPA is supporting evidence |

| R03 | Customer Database data-loss exposure due to failure to meet its RPO | Actual RPO 20 minutes against 15-minute target |

| R04 | Security Monitoring and Logging recovery exposure due to missing offline or immutable backup | BCDR audit failure |

| R05 | Public Website recovery exposure due to fewer than three backup copies | BCDR audit failure |



## 4. Modelling methodology



The model uses three principal variables:



- Threat Event Frequency (TEF): estimated number of relevant threat events per year.

- Vulnerability: estimated probability that a threat event results in a loss event.

- Loss Magnitude: estimated financial impact of each loss event.



Loss Event Frequency is modelled using:



LEF = TEF × Vulnerability



The simulation samples TEF, vulnerability and loss magnitude from triangular distributions defined by minimum, most-likely and maximum estimates.



Annual loss-event counts are sampled using a Poisson distribution with the simulated LEF as its expected rate. The financial severity of each loss event is sampled independently from the corresponding loss-magnitude distribution.



Annual losses are aggregated separately for each risk.



## 5. Frequency and financial-loss assumptions



All financial amounts are in Nigerian naira (NGN).



| Risk | TEF minimum | TEF most likely | TEF maximum | Vulnerability minimum | Vulnerability most likely | Vulnerability maximum | Loss minimum | Loss most likely | Loss maximum |

|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|

| R01 | 2 | 4 | 6 | 0.25 | 0.40 | 0.60 | 20,000,000 | 60,000,000 | 150,000,000 |

| R02 | 1 | 2 | 3 | 0.20 | 0.35 | 0.50 | 15,000,000 | 50,000,000 | 120,000,000 |

| R03 | 0.5 | 1 | 2 | 0.10 | 0.20 | 0.30 | 5,000,000 | 20,000,000 | 60,000,000 |

| R04 | 0.2 | 0.5 | 1 | 0.20 | 0.35 | 0.50 | 3,000,000 | 12,000,000 | 40,000,000 |

| R05 | 0.5 | 1 | 2 | 0.10 | 0.20 | 0.35 | 2,000,000 | 8,000,000 | 25,000,000 |



## 6. Assumption limitations



- Frequency, vulnerability and financial-loss values are illustrative estimates.

- They are not derived from measured historical incident frequencies, insurance claims, vendor financial statements or verified incident costs.

- Vendor risk scores are not interpreted as incident probabilities.

- The estimates are intended to demonstrate a reproducible quantitative risk model.

- The model does not claim that a loss will occur at the simulated frequency.

- The results depend on the assumptions and should be reviewed if better organisational data becomes available.



## 7. Simulation configuration



| Parameter | Value |

|---|---|

| Simulation method | FAIR-style Monte Carlo |

| Initial iteration count | 10,000 |

| Random seed | 42 |

| Currency | NGN |

| Frequency distribution | Triangular |

| Vulnerability distribution | Triangular |

| Loss magnitude distribution | Triangular |

| Annual event-count distribution | Poisson |

| Reporting metrics | Mean annual loss and 95th-percentile annual loss |

| Risk scenarios | Five |



The iteration count is an implementation choice, not an assignment-prescribed value.



## 8. Required outputs



1. `fair_monte_carlo.py` – simulation script.

2. `risk_model_assumptions.md` – modelling assumptions.

3. `risk_simulation_results.csv` – mean annual loss and 95th-percentile annual loss per risk.

4. `loss_exceedance.csv` – annual loss exceedance data per risk.

5. `loss_exceedance.png` – loss exceedance chart.
