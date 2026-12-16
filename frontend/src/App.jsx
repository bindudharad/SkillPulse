import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { FilterProvider } from "./context/FilterContext";
import ScrollProgressBar from "./components/motion/ScrollProgressBar";
import PageTransition from "./components/motion/PageTransition";
import Navbar from "./components/layout/Navbar";
import Footer from "./components/layout/Footer";
import Loading from "./components/common/Loading";
import Overview from "./pages/Overview";

const SkillTrends = lazy(() => import("./pages/SkillTrends"));
const GeographicAnalysis = lazy(() => import("./pages/GeographicAnalysis"));
const RoleAnalysis = lazy(() => import("./pages/RoleAnalysis"));
const SkillExplorer = lazy(() => import("./pages/SkillExplorer"));
const SalaryInsights = lazy(() => import("./pages/SalaryInsights"));
const Clustering = lazy(() => import("./pages/Clustering"));
const DataSources = lazy(() => import("./pages/DataSources"));
const ModelPerformance = lazy(() => import("./pages/ModelPerformance"));
const NotFound = lazy(() => import("./pages/NotFound"));

export default function App() {
  return (
    <BrowserRouter>
      <FilterProvider>
        <ScrollProgressBar />
        <div className="ambient" aria-hidden="true" />
        <div className="app-container">
          <Navbar />
          <main className="main-view">
            <PageTransition>
              <Suspense fallback={<Loading message="Loading page..." />}>
                <Routes>
                  <Route path="/" element={<Overview />} />
                  <Route path="/trends" element={<SkillTrends />} />
                  <Route path="/geography" element={<GeographicAnalysis />} />
                  <Route path="/roles" element={<RoleAnalysis />} />
                  <Route path="/explorer" element={<SkillExplorer />} />
                  <Route path="/skills" element={<Navigate to="/explorer" replace />} />
                  <Route path="/cities" element={<Navigate to="/geography" replace />} />
                  <Route path="/salaries" element={<SalaryInsights />} />
                  <Route path="/clustering" element={<Clustering />} />
                  <Route path="/models" element={<ModelPerformance />} />
                  <Route path="/sources" element={<DataSources />} />
                  <Route path="*" element={<NotFound />} />
                </Routes>
              </Suspense>
            </PageTransition>
          </main>
          <Footer />
        </div>
      </FilterProvider>
    </BrowserRouter>
  );
}
