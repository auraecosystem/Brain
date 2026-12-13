# Brain Predictive Intelligence (BPI)

BPI is an **optional R-based analytics extension** for Brain. The Python core
remains usable without R or third-party Python packages.

## Modules

- **Lifespan analysis:** cohort-level Cox proportional-hazards model,
  survival curves, optional covariate-based curves, and diagnostics.
- **Creation forecasting:** caller-supplied annual invention counts forecast
  with ARIMA. The included demonstration data is synthetic.

## Requirements

- Python 3.10 or newer.
- R 4.1 or newer.
- R packages: `survival`, `readr`, `dplyr`, `forecast`, and `jsonlite`.

Install R dependencies explicitly:

```r
install.packages(c("survival", "readr", "dplyr", "forecast", "jsonlite"))
```

No dependencies are installed automatically.

## Direct R usage

```r
source("integrations/predictive-intelligence/R/brain_predictive.R")

# event: 1 = observed event; 0 = right-censored.
fit <- brain_predict_lifespan("path/to/lifespan.csv")
print(summary(fit$model))
print(fit$proportional_hazards_test)

# Optional covariate profiles; categorical levels must match training data.
individual <- brain_predict_lifespan(
  "path/to/lifespan.csv",
  newdata = readr::read_csv("path/to/prediction_cohort.csv")
)

demo <- brain_creation_demo_data() # synthetic only
forecast <- brain_forecast_creation(demo, horizon = 5)
print(forecast$forecast)
```

## Python-to-R bridge

The adapter is optional and uses a fixed JSON-over-stdin/stdout protocol.
It invokes a fixed repository-owned R script with `shell=False`, a timeout,
and a response-size limit. It does not evaluate request-supplied R code.

```python
from brain import RscriptPredictiveBridge

bridge = RscriptPredictiveBridge(timeout=45)

# Uses the cohort CSV contract below.
result = bridge.lifespan("path/to/lifespan.csv")
print(result["cohort_curve"])

# At least 8 consecutive annual observations.
observations = [
    {"year": year, "inventions": count}
    for year, count in [
        (2015, 12), (2016, 14), (2017, 13), (2018, 16),
        (2019, 18), (2020, 20), (2021, 19), (2022, 23)
    ]
]
forecast = bridge.creation(observations, horizon=3)
print(forecast["mean"])
```

The adapter raises `PredictiveBridgeError` for missing Rscript, timeouts,
non-zero process exits, malformed responses, and R-side errors. Input
validation errors are raised as `ValueError` or `FileNotFoundError`.

## Lifespan data contract and safeguards

Required columns: `duration`, `event`, `age`, `gender`, `weight`,
`height`, `blood_pressure`, `smoker`, `alcohol`, `exercise_freq`,
`diabetes`, `heart_disease`, `cancer`, `cholesterol`, and
`urban_residence`.

- Duration is positive follow-up time in a consistent unit.
- Event is binary: 1 for the event of interest and 0 for right-censoring.
- Height is in centimetres; weight is in kilograms.
- Missing values are rejected; no silent imputation is performed.
- Prediction categories must match levels represented in training data.
- Check proportional-hazards assumptions, model fit, calibration, censoring,
  missingness, and external validation before interpreting results.

The model estimates population-derived survival probabilities. It does not
determine an individual's lifespan, predict a death date, diagnose disease,
or recommend treatment. Use appropriately consented, de-identified data with
suitable governance.

## Creation data contract

Creation observations require unique, consecutive annual `year` values and
finite, non-negative `inventions` counts. The baseline is univariate ARIMA;
GDP, technology index, and startup counts are not silently used. A multivariate
model needs a separately specified and validated design and future predictors.

Forecast intervals represent model uncertainty, not guarantees. Synthetic
demo values must never be presented as observed historical statistics.

## Integration boundary

The Python adapter is an explicit subprocess bridge, not a network service.
It is not automatically invoked by `BrainCore.think()`, does not persist
models, and does not transfer data except when a caller explicitly invokes
the adapter and supplies a file. The caller is responsible for authorizing
file access and governing sensitive inputs.
