export type RiskLevel = "low" | "medium" | "high" | "critical";
export type Severity = "low" | "medium" | "high" | "severe";
export type Role = "farmer" | "extension" | "expert" | "admin";
export type Language = "en" | "gu" | "mr" | "hi";

export type ExpertStatus = "pending" | "verified" | "corrected" | "lab-referred";

export interface Farm {
  id: string;
  farmerName: string;
  crop: string;
  variety: string;
  village: string;
  district: string;
  state: string;
  position: [number, number];
  sowingDate: string;
  cropStage: string;
  farmSizeAcres: number;
  soilType: string;
  irrigationType: string;
}

export interface WeatherNow {
  tempC: number;
  humidity: number;
  windKph: number;
  rainfallMm: number;
  condition: string;
  forecast: { day: string; minC: number; maxC: number; rainChance: number }[];
}

export interface DiseaseScan {
  id: string;
  farmId: string;
  crop: string;
  disease: string;
  confidence: number;
  severity: Severity;
  risk: RiskLevel;
  date: string;
  symptoms: string[];
  recommendation: string;
  followUp: string;
  expertStatus: ExpertStatus;
  imageUrl?: string;
}

export interface PestDetection {
  id: string;
  farmId: string;
  crop: string;
  pest: string;
  count: number;
  confidence: number;
  severity: Severity;
  outbreakRisk: RiskLevel;
  date: string;
  recommendation: string;
  historicalAvgCount: number;
}

export interface AlertItem {
  id: string;
  type: "disease" | "pest" | "weather" | "inspection" | "follow-up" | "expert" | "lab";
  severity: RiskLevel;
  title: string;
  message: string;
  date: string;
  read: boolean;
}

export interface Hotspot {
  id: string;
  name: string;
  kind: "farm" | "disease" | "pest" | "region";
  position: [number, number];
  risk: RiskLevel;
  crop: string;
  issue: string;
  radiusKm: number;
  reportedDate: string;
  farmsAffected: number;
}

export interface ExpertValidationRecord {
  id: string;
  scanId: string;
  crop: string;
  aiPrediction: string;
  aiConfidence: number;
  expertName: string;
  expertRole: string;
  status: ExpertStatus;
  comment: string;
  correctedDiagnosis?: string;
  labReferral?: string;
  timestamp: string;
}

export interface HistoryEvent {
  id: string;
  date: string;
  kind: "scan" | "advisory" | "expert" | "action" | "follow-up" | "alert";
  title: string;
  detail: string;
  outcome?: string;
}

export interface RiskPoint {
  label: string;
  diseaseRisk: number;
  pestRisk: number;
  cropHealth: number;
}

export interface Advisory {
  id: string;
  title: string;
  detail: string;
  due: string;
  done: boolean;
  category: "disease" | "pest" | "weather" | "nutrition" | "follow-up";
}

export interface MonitoredFarmRow {
  id: string;
  farmer: string;
  village: string;
  crop: string;
  healthScore: number;
  diseaseRisk: RiskLevel;
  pestRisk: RiskLevel;
  lastScan: string;
  openAlerts: number;
}

export interface ActivityItem {
  id: string;
  time: string;
  text: string;
  kind: "scan" | "alert" | "expert" | "advisory" | "registration";
}

export interface DetectionResult {
  disease: string;
  confidence: number;
  severity: Severity;
  risk: RiskLevel;
  symptoms: string[];
  recommendation: string;
  followUp: string;
  alternatives: { name: string; confidence: number }[];
}

export interface PestResult {
  pest: string;
  count: number;
  confidence: number;
  severity: Severity;
  outbreakRisk: RiskLevel;
  recommendation: string;
  weeklyCounts: { week: string; count: number }[];
}
