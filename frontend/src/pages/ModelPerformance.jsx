import { Sparkles, Layers, Trees, TrendingUp, ToggleLeft, Split } from "lucide-react";
import PageHeader from "../components/layout/PageHeader";

const IMPLEMENTED_MODELS = [
  {
    id: "kmeans",
    name: "K-Means Clustering",
    roleBadge: "Used Live in App",
    isActive: true,
    icon: Sparkles,
    whatDoesItDo: "Groups similar skills together.",
    usedInSkillPulse: "Groups technology skills based on job demand.",
  },
  {
    id: "gradient-boosting",
    name: "Gradient Boosting (XGBoost & LightGBM)",
    roleBadge: "Used Live in App",
    isActive: true,
    icon: Layers,
    whatDoesItDo: "Learns from mistakes to make better predictions.",
    usedInSkillPulse: "Predicts salaries and recommends job roles.",
  },
  {
    id: "random-forest",
    name: "Random Forest",
    roleBadge: "Evaluated Benchmark",
    isActive: false,
    icon: Trees,
    whatDoesItDo: "Uses many decision trees to make one prediction.",
    usedInSkillPulse: "Tested for salary and work-mode prediction.",
  },
  {
    id: "linear-regression",
    name: "Linear Regression (Ridge & ElasticNet)",
    roleBadge: "Evaluated Benchmark",
    isActive: false,
    icon: TrendingUp,
    whatDoesItDo: "Predicts numbers like salary.",
    usedInSkillPulse: "Tested for salary prediction.",
  },
  {
    id: "logistic-regression",
    name: "Logistic Regression",
    roleBadge: "Evaluated Benchmark",
    isActive: false,
    icon: ToggleLeft,
    whatDoesItDo: "Predicts categories.",
    usedInSkillPulse: "Tested for job-role and work-mode classification.",
  },
  {
    id: "linear-svc",
    name: "Linear Support Vector Classifier (Linear SVC)",
    roleBadge: "Evaluated Benchmark",
    isActive: false,
    icon: Split,
    whatDoesItDo: "Separates data into different groups.",
    usedInSkillPulse: "Tested for job-role recommendation.",
  },
];

export default function ModelPerformance() {
  return (
    <div className="page-stack">
      <PageHeader
        kicker="Simple ML Learning Guide"
        title="Machine Learning Models"
        description="Discover the machine learning techniques used in SkillPulse and understand how they work."
        badge={`${IMPLEMENTED_MODELS.length} Implemented Algorithms`}
      />

      <section className="analytics-grid" aria-label="Machine learning models used in SkillPulse">
        {IMPLEMENTED_MODELS.map((model) => {
          const Icon = model.icon;
          return (
            <article key={model.id} className="neu-card interactive ml-guide-card">
              <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
                <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", gap: 12 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                    <div className="metric-icon">
                      <Icon size={18} />
                    </div>
                    <h2 className="card-title" style={{ margin: 0, fontSize: 17 }}>
                      {model.name}
                    </h2>
                  </div>
                  <span className={`ml-guide-badge ${model.isActive ? "active" : "benchmark"}`}>
                    {model.roleBadge}
                  </span>
                </div>

                <div>
                  <div className="ml-guide-section-label">What does it do?</div>
                  <p className="ml-guide-text">{model.whatDoesItDo}</p>
                </div>
              </div>

              <div className="ml-guide-usage">
                <div className="ml-guide-section-label" style={{ color: "var(--color-ok)" }}>
                  Used in SkillPulse
                </div>
                {model.usedInSkillPulse}
              </div>
            </article>
          );
        })}
      </section>
    </div>
  );
}
