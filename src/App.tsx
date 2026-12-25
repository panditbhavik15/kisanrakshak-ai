import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { LoadingState } from "@/components/shared/States";

const Landing = lazy(() => import("@/pages/Landing"));
const FarmerDashboard = lazy(() => import("@/pages/FarmerDashboard"));
const CropRegistration = lazy(() => import("@/pages/CropRegistration"));
const DiseaseDetection = lazy(() => import("@/pages/DiseaseDetection"));
const PestDetectionPage = lazy(() => import("@/pages/PestDetection"));
const RiskPrediction = lazy(() => import("@/pages/RiskPrediction"));
const HotspotMap = lazy(() => import("@/pages/HotspotMap"));
const ExpertValidation = lazy(() => import("@/pages/ExpertValidation"));
const Alerts = lazy(() => import("@/pages/Alerts"));
const FarmHistory = lazy(() => import("@/pages/FarmHistory"));
const AdminDashboard = lazy(() => import("@/pages/AdminDashboard"));
const ResearchOverview = lazy(() => import("@/pages/research/Overview"));
const DiseasePrediction = lazy(() => import("@/pages/research/DiseasePrediction"));
const Explainability = lazy(() => import("@/pages/research/Explainability"));
const DatasetEvaluation = lazy(() => import("@/pages/research/DatasetEvaluation"));
const ModelComparison = lazy(() => import("@/pages/research/ModelComparison"));
const ResearchReports = lazy(() => import("@/pages/research/ResearchReports"));
const ResearchSettings = lazy(() => import("@/pages/research/Settings"));

function PageFallback() {
  return (
    <div className="mx-auto max-w-3xl py-16">
      <LoadingState rows={5} />
    </div>
  );
}

export default function App() {
  return (
    <Suspense fallback={<PageFallback />}>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route element={<DashboardLayout />}>
          <Route path="/dashboard" element={<FarmerDashboard />} />
          <Route path="/register" element={<CropRegistration />} />
          <Route path="/detect" element={<DiseaseDetection />} />
          <Route path="/pest" element={<PestDetectionPage />} />
          <Route path="/risk" element={<RiskPrediction />} />
          <Route path="/map" element={<HotspotMap />} />
          <Route path="/expert" element={<ExpertValidation />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/history" element={<FarmHistory />} />
          <Route path="/admin" element={<AdminDashboard />} />
          <Route path="/research" element={<ResearchOverview />} />
          <Route path="/research/predict" element={<DiseasePrediction />} />
          <Route path="/research/explain" element={<Explainability />} />
          <Route path="/research/datasets" element={<DatasetEvaluation />} />
          <Route path="/research/models" element={<ModelComparison />} />
          <Route path="/research/reports" element={<ResearchReports />} />
          <Route path="/research/settings" element={<ResearchSettings />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
