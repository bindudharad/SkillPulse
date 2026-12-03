import { ArrowUpRight, Compass } from "lucide-react";
import TextReveal from "../motion/TextReveal";
import Reveal from "../motion/Reveal";
import MagneticButton from "../motion/MagneticButton";
import SkillUniverse3D from "../3d/SkillUniverse3D";

export default function HeroSection({ topSkill, totalJobs }) {
  return (
    <section className="hero hero-compact">
      <div className="hero-content">
        <Reveal delay={20}>
          <div className="eyebrow">
            <span className="dot" />
            INDIA TECHNOLOGY JOB MARKET INTELLIGENCE
          </div>
        </Reveal>

        <TextReveal
          as="h1"
          className="hero-title hero-title-compact"
          initialDelayMs={80}
          staggerMs={100}
          lines={[
            { text: "Understand Skills." },
            { text: "Discover Opportunities.", accent: true },
          ]}
        />

        <Reveal delay={280}>
          <p className="hero-copy">
            Explore the technologies Indian companies demand and discover the changing landscape of
            the technology job market.
          </p>
        </Reveal>

        <Reveal delay={360}>
          <div className="hero-actions">
            <MagneticButton to="/trends" className="primary-btn">
              Explore Skill Trends <ArrowUpRight size={16} />
            </MagneticButton>
            <MagneticButton to="/roles" className="secondary-btn">
              <Compass size={16} color="var(--blue)" />
              Explore Job Roles
            </MagneticButton>
          </div>
        </Reveal>
      </div>

      <Reveal delay={180}>
        <SkillUniverse3D topSkill={topSkill} totalJobs={totalJobs} compact />
      </Reveal>
    </section>
  );
}
