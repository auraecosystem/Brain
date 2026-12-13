#!/usr/bin/env Rscript

# Fixed JSON protocol for Brain's optional Python-to-R adapter.
# No eval/source paths are accepted from request data.
suppressPackageStartupMessages({
  if (!requireNamespace("jsonlite", quietly = TRUE)) {
    stop("Missing R package: jsonlite")
  }
})

request <- jsonlite::fromJSON(file("stdin"), simplifyVector = TRUE)
respond <- function(value) {
  cat(jsonlite::toJSON(value, auto_unbox = TRUE, null = "null",
                       dataframe = "rows", digits = NA))
}

tryCatch({
  if (is.null(request$operation) || length(request$operation) != 1) {
    stop("operation must be a single string")
  }

  script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
  if (length(script_arg) != 1) stop("Cannot resolve bridge script location")
  script_path <- sub("^--file=", "", script_arg[[1]])
  module_path <- file.path(
    dirname(normalizePath(script_path, winslash = "/", mustWork = TRUE)),
    "brain_predictive.R"
  )
  source(module_path, local = TRUE)

  if (identical(request$operation, "lifespan")) {
    if (is.null(request$lifespan_file) || length(request$lifespan_file) != 1) {
      stop("lifespan_file is required")
    }
    result <- brain_predict_lifespan(
      request$lifespan_file,
      if (is.null(request$newdata_file)) NULL else
        readr::read_csv(request$newdata_file, show_col_types = FALSE)
    )
    base <- summary(result$cohort_reference_curve)
    payload <- list(
      ok = TRUE,
      operation = "lifespan",
      rows = result$training_rows,
      coefficients = stats::coef(result$model),
      cohort_curve = list(
        time = base$time,
        survival = base$surv,
        lower_95 = base$lower,
        upper_95 = base$upper
      ),
      proportional_hazards_test = unclass(result$proportional_hazards_test$table)
    )
    if (!is.null(result$individual_survival_curves)) {
      individual <- summary(result$individual_survival_curves)
      payload$individual_curves <- list(
        time = individual$time,
        survival = individual$surv
      )
    }
    respond(payload)
  } else if (identical(request$operation, "creation")) {
    if (is.null(request$observations) || is.null(request$horizon)) {
      stop("observations and horizon are required")
    }
    observations <- as.data.frame(request$observations)
    temporary_csv <- tempfile(fileext = ".csv")
    utils::write.csv(observations, temporary_csv, row.names = FALSE)
    result <- brain_forecast_creation(
      readr::read_csv(temporary_csv, show_col_types = FALSE),
      as.integer(request$horizon)
    )
    unlink(temporary_csv)
    fc <- result$forecast
    respond(list(
      ok = TRUE,
      operation = "creation",
      years = result$forecast_years,
      mean = as.numeric(fc$mean),
      lower_80 = as.numeric(fc$lower[, "80%"]),
      upper_80 = as.numeric(fc$upper[, "80%"]),
      lower_95 = as.numeric(fc$lower[, "95%"]),
      upper_95 = as.numeric(fc$upper[, "95%"]),
      model = as.character(stats::arimaorder(result$model))
    ))
  } else {
    stop("unsupported operation")
  }
}, error = function(error) {
  respond(list(ok = FALSE, error = conditionMessage(error)))
  quit(status = 0)
})
