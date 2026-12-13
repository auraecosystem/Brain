# Brain Predictive Intelligence (BPI)
#
# Optional R integration. The Python BrainCore remains standard-library-only;
# this module is loaded explicitly by deployments that install the R packages
# listed in this directory's README.

brain_require_packages <- function(packages) {
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing)) {
    stop(
      "Missing R packages: ", paste(missing, collapse = ", "),
      ". See integrations/predictive-intelligence/README.md."
    )
  }
}

brain_validate_columns <- function(data, required, label = "data") {
  missing <- setdiff(required, names(data))
  if (length(missing)) {
    stop(label, " is missing required columns: ", paste(missing, collapse = ", "))
  }
  invisible(TRUE)
}

# Fit a Cox proportional-hazards model from cohort-level follow-up data.
# event must be 1 for the observed event and 0 for right-censoring.
brain_predict_lifespan <- function(lifespan_file, newdata = NULL) {
  brain_require_packages(c("survival", "readr", "dplyr"))

  data <- readr::read_csv(lifespan_file, show_col_types = FALSE)
  required <- c(
    "duration", "event", "age", "gender", "weight", "height",
    "blood_pressure", "smoker", "alcohol", "exercise_freq",
    "diabetes", "heart_disease", "cancer", "cholesterol",
    "urban_residence"
  )
  brain_validate_columns(data, required, "lifespan data")

  data <- data |>
    dplyr::mutate(
      duration = as.numeric(duration),
      event = as.integer(event),
      age = as.numeric(age),
      weight = as.numeric(weight),
      height = as.numeric(height),
      bmi = weight / (height / 100)^2,
      blood_pressure = as.numeric(blood_pressure),
      exercise_freq = as.numeric(exercise_freq),
      cholesterol = as.numeric(cholesterol),
      gender = factor(gender),
      smoker = factor(smoker),
      alcohol = factor(alcohol),
      diabetes = factor(diabetes),
      heart_disease = factor(heart_disease),
      cancer = factor(cancer),
      urban_residence = factor(urban_residence)
    )

  if (anyNA(data[, required])) {
    stop("Lifespan data contains missing values; apply a documented missing-data policy first.")
  }
  if (any(!is.finite(data$duration)) || any(data$duration <= 0)) {
    stop("duration must contain finite, positive follow-up times.")
  }
  if (any(!data$event %in% c(0L, 1L))) {
    stop("event must contain only 0 (censored) and 1 (observed event).")
  }
  if (any(!is.finite(data$bmi)) || any(data$height <= 0)) {
    stop("height and BMI values must be valid and finite.")
  }

  model <- survival::coxph(
    survival::Surv(duration, event) ~ age + gender + bmi +
      blood_pressure + smoker + alcohol + exercise_freq +
      diabetes + heart_disease + cancer + cholesterol +
      urban_residence,
    data = data,
    x = TRUE,
    y = TRUE,
    model = TRUE
  )

  prediction <- NULL
  if (!is.null(newdata)) {
    brain_validate_columns(newdata, required[3:length(required)], "newdata")
    newdata <- as.data.frame(newdata)
    newdata$bmi <- as.numeric(newdata$weight) /
      (as.numeric(newdata$height) / 100)^2

    factor_columns <- c(
      "gender", "smoker", "alcohol", "diabetes",
      "heart_disease", "cancer", "urban_residence"
    )
    for (column in factor_columns) {
      newdata[[column]] <- factor(
        newdata[[column]],
        levels = levels(data[[column]])
      )
    }
    if (anyNA(newdata[, factor_columns])) {
      stop("newdata contains unseen or missing categorical levels.")
    }
    if (any(!is.finite(newdata$bmi)) || any(as.numeric(newdata$height) <= 0)) {
      stop("newdata must contain valid positive heights and finite BMI values.")
    }
    prediction <- survival::survfit(model, newdata = newdata)
  }

  list(
    model = model,
    cohort_reference_curve = survival::survfit(model),
    individual_survival_curves = prediction,
    proportional_hazards_test = survival::cox.zph(model),
    training_rows = nrow(data),
    data = data
  )
}

# Example-only data. These values are synthetic and are not historical facts.
brain_creation_demo_data <- function() {
  data.frame(
    year = 2000:2020,
    inventions = c(
      5, 7, 6, 8, 10, 12, 14, 13, 15, 17, 19,
      21, 23, 22, 24, 26, 27, 28, 30, 31, 33
    )
  )
}

# Forecast invention counts from supplied annual observations.
# tech_index, GDP and startups are intentionally not silently ignored:
# add them only through a separately validated ARIMAX/regression model.
brain_forecast_creation <- function(data, horizon = 5) {
  brain_require_packages("forecast")
  brain_validate_columns(data, c("year", "inventions"), "creation data")

  if (length(horizon) != 1L || is.na(horizon) ||
      horizon < 1 || horizon != as.integer(horizon)) {
    stop("horizon must be a single positive integer.")
  }
  data <- data[order(data$year), , drop = FALSE]
  if (anyNA(data$year) || anyNA(data$inventions) ||
      anyDuplicated(data$year) || any(diff(data$year) != 1)) {
    stop("Creation data must have complete, unique, consecutive annual observations.")
  }
  if (any(!is.finite(data$inventions)) || any(data$inventions < 0)) {
    stop("inventions must contain finite, non-negative counts.")
  }
  if (nrow(data) < 8L) {
    stop("At least 8 annual observations are required for this baseline.")
  }

  series <- stats::ts(
    data$inventions,
    start = min(data$year),
    frequency = 1
  )
  model <- forecast::auto.arima(series, seasonal = FALSE)
  prediction <- forecast::forecast(
    model,
    h = as.integer(horizon),
    level = c(80, 95)
  )

  list(
    model = model,
    forecast = prediction,
    training_data = data,
    forecast_years = (max(data$year) + 1):(max(data$year) + horizon)
  )
}
