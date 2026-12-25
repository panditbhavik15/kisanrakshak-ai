export interface PerClassMetric {
  label: string;
  support: number;
  precision: number;
  recall: number;
  f1: number;
}

export interface CalibrationSummary {
  samples: number;
  ece: number;
  nll: number;
  brier: number;
  reliability: {
    bin: number;
    lower: number;
    upper: number;
    count: number;
    mean_confidence: number;
    accuracy: number;
    gap: number;
  }[];
}

export interface EvaluationRow {
  model: string;
  dataset: string;
  role: string;
  domain: string;
  model_size_bytes: number;
  inference_ms_per_image: number;
  fit_seconds: number;
  calibration_fit_peak_memory_bytes: number;
  temperature: number;
  samples: number;
  metrics: {
    accuracy: number;
    macro_precision: number;
    macro_recall: number;
    macro_f1: number;
    predictions_outside_labels: number;
    labels: string[];
    per_class: PerClassMetric[];
  };
  confusion_matrix: number[][];
  confusion_matrix_labels: string[];
  calibration_before: CalibrationSummary;
  calibration_after: CalibrationSummary;
  abstention: {
    threshold: number;
    abstention_rate: number;
    coverage: number;
    selective_accuracy: number | null;
    accepted_samples: number;
    abstained_samples: number;
  };
  missing_classes: string[];
  predicted_missing_classes: string[];
  raw_prediction_agreement: number;
}

export interface ModelComparisonRow {
  model: string;
  mean_macro_f1: number;
  mean_accuracy: number;
  mean_ece_before: number;
  mean_ece_after: number;
  mean_nll_before: number;
  mean_nll_after: number;
  mean_inference_ms_per_image: number;
  fit_seconds: number;
  model_size_bytes: number;
  calibration_fit_peak_memory_bytes: number;
  temperature: number;
  evaluated_datasets: string[];
  rank_by_mean_macro_f1: number;
}

export interface DatasetSummary {
  name: string;
  role: string;
  domain: string;
  source: string;
  license: string;
  root: string;
  images: number;
  classes: string[];
  class_counts: Record<string, number>;
  class_count: number;
  largest_class: number;
  smallest_class: number;
  imbalance_ratio: number;
  imbalanced: boolean;
  missing_classes: string[];
  duplicates_removed: number;
  leakage_removed: number;
}

export interface TopRegion {
  region: string;
  row: number;
  col: number;
  probability_drop: number;
  share: number;
}

export interface ExplanationInfo {
  model: string;
  sample_path: string;
  sample_label: string;
  original_path: string;
  overlay_path: string;
  method: string;
  grid: number;
  target_class: string;
  base_probability: number;
  max_probability_drop: number;
  total_probability_drop: number;
  heatmap: number[][];
  top_regions: TopRegion[];
  attribution_note: string;
}

export interface ResearchReport {
  schema_version: string;
  engine_version: string;
  run_label: string;
  generated_at_utc: string;
  config: {
    path: string;
    sha256: string;
    seed: number;
    image_size: number;
    calibration_fraction: number;
    abstain_threshold: number;
    explain_grid: number;
    models: string[];
  };
  reproducibility: {
    command: string;
    seed: number;
    config_sha256: string;
    git: { commit: string | null; dirty: boolean | null };
    versions: Record<string, string>;
    feature_version: string;
    note: string;
  };
  summary: {
    models: number;
    evaluation_datasets: number;
    evaluation_images: number;
    training_images: number;
    calibration_images: number;
    classes: string[];
    best_model_by_sample_mean_macro_f1: string;
    headline_disclaimer: string;
  };
  datasets: {
    train: {
      name: string;
      domain: string;
      source: string;
      license: string;
      root: string;
      images_available: number;
      fit: { images: number; classes: string[]; class_counts: Record<string, number>; imbalanced: boolean; imbalance_ratio: number };
      calibration: { images: number; classes: string[]; class_counts: Record<string, number>; imbalanced: boolean; imbalance_ratio: number };
      fit_duplicates_removed: number;
      calibration_duplicates_removed: number;
    };
    evaluation: DatasetSummary[];
  };
  leakage: {
    exact_duplicate_files_removed: number;
    items: { dataset: string; path: string; label: string; reason: string; where: string }[];
    rule: string;
  };
  evaluations: EvaluationRow[];
  model_comparison: ModelComparisonRow[];
  explanation_example: ExplanationInfo;
  methodology: string[];
  limitations: string[];
  notes: Record<string, string>;
}

export interface TopKPrediction {
  label: string;
  probability: number;
  raw_probability: number;
}

export interface PredictionResponse {
  model: string;
  prediction: string;
  prediction_index: number;
  raw_prediction: string;
  raw_confidence: number;
  calibrated_confidence: number;
  uncertainty_score: number;
  entropy: number;
  temperature: number;
  threshold: number;
  abstained: boolean;
  abstain_message: string | null;
  calibration_note: string;
  top_k: TopKPrediction[];
  explanation?: {
    method: string;
    grid: number;
    target_class: string;
    base_probability: number;
    max_probability_drop: number;
    total_probability_drop: number;
    heatmap: number[][];
    top_regions: TopRegion[];
    attribution_note: string;
    overlay_png_base64: string;
  };
}

export interface HealthResponse {
  status: string;
  engine_version: string;
  model: string;
  classes: string[];
  temperature: number;
  default_threshold: number;
  report_available: boolean;
}
