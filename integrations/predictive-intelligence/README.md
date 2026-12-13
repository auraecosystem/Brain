# Brain Predictive Intelligence (BPI)

BPI is an **optional R-based analytics extension** for Brain. It does not change
BrainCore's Python standard-library runtime or claim that Brain has a trained
neural model, hosted service, or built-in prediction API.

## Modules

- **Lifespan analysis:** cohort-level Cox proportional-hazards model,
  survival curves, individual covariate survival curves, and proportional-
  hazards diagnostics.
- **Creation forecasting:** annual invention-count forecasting with ARIMA.
  The caller supplies observed data; a clearly labelled synthetic demo dataset
  is also provided.

## Requirements

- R 4.1 or newer (base pipe syntax is used).
- R packages: `survival`, `readr`, `dplyr`, and `forecast`.

Install the dependencies explicitly:

```r
install.packages(c("survival", "readr", "dplyr", "forecast"))
```

No package is installed automatically by the module.

## Usage

From the repository root:

```r
source("integrations/predictive-intelligence/R/brain_predictive.R")

# Cohort follow-up CSV; event: 1 = observed event, 0 = right-censored.
lifespan <- brain_predict_lifespan("path/to/lifespan.csv")
print(summary(lifespan$model))
print(lifespan$proportional_hazards_test)

# Optional newdata must contain the predictor columns used by the model.
# The returned curves are conditional survival estimates, not a death date.
individual <- brain_predict_lifespan(
  "path/to/lifespan.csv",
  newdata = readr::read_csv("path/to/prediction_cohort.csv")
)

# Synthetic demonstration only; not real-world invention history.
demo <- brain_creation_demo_data()
creation <- brain_forecast_creation(demo, horizon = 5)
print(creation$forecast)
```

## Data contract and safeguards

### Lifespan data

Required columns: `duration`, `event`, `age`, `gender`, `weight`,
`height`, `blood_pressure`, `smoker`, `alcohol`, `exercise_freq`,
`diabetes`, `heart_disease`, `cancer`, `cholesterol`, and
`urban_residence`.

- Duration is positive follow-up time in a consistent unit.
- Event is binary: 1 for the event of interest and 0 for right-censoring.
- Height is in centimetres; weight is in kilograms.
- Missing values are rejected rather than silently dropped or imputed.
- Prediction categories must match levels represented in training data.
- Check proportional-hazards diagnostics, model fit, calibration, censoring,
  missingness, and external validation before interpreting results.

This model estimates survival probabilities for a defined study population.
It does **not** determine an individual's lifespan, predict a death date, or
provide a medical diagnosis or treatment recommendation. Use only appropriately
consented, de-identified data with suitable governance.

### Creation data

Required columns: consecutive, unique annual `year` values and non-negative
`inventions` counts. The baseline is univariate ARIMA. It does not use GDP,
technology index, or startup counts. Those variables require a separately
specified and validated multivariate model with future predictor values.

The bundled demo values are synthetic and must never be presented as observed
historical statistics. Forecast intervals express model uncertainty, not
guarantees.

## Integration boundary

BPI is currently a library-level R extension. It is not yet connected to
BrainCore, does not expose an HTTP endpoint, and does not persist model objects.
A future bridge should be designed as an explicit adapter with versioned input
and output schemas, subprocess isolation, timeouts, and no implicit transfer of
sensitive health data.
