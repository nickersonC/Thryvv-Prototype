import { Card } from "@mantine/core";
import "../../styles/index.css";

// ─── Types ────────────────────────────────────────────────────────────────────

export type CourseEntry = {
  rank: number;
  name: string;
  completionRate: number; // 0–100
};

type CourseCompletionCardProps = {
  title?: string;
  subtitle?: string;
  topCompleted?: CourseEntry[];
  leastCompleted?: CourseEntry[];
  loading?: boolean;
};

// ─── Sub-components ───────────────────────────────────────────────────────────

type CourseItemProps = CourseEntry & {
  variant: "top" | "least";
};

function CourseItem({ rank, name, completionRate, variant }: CourseItemProps) {
  return (
    <div className={`keyword-item course-item course-item--${variant}`}>
      <div className={`keyword-item__badge course-item__badge course-item__badge--${variant}`}>
        {rank}
      </div>
      <span className="keyword-item__label course-item__name">{name}</span>
      <span className={`course-item__pill course-item__pill--${variant}`}>
        {completionRate}%
      </span>
    </div>
  );
}

type SectionProps = {
  heading: string;
  icon: string;
  courses: CourseEntry[];
  variant: "top" | "least";
};

function CourseSection({ heading, icon, courses, variant }: SectionProps) {
  return (
    <div className="course-section">
      <div className="course-section__header">
        <span className="course-section__icon">{icon}</span>
        <span className={`course-section__heading course-section__heading--${variant}`}>
          {heading}
        </span>
      </div>
      <div className="keywords-card__grid">
        {courses.map((course) => (
          <CourseItem key={course.rank} {...course} variant={variant} />
        ))}
      </div>
    </div>
  );
}

// ─── Main card ────────────────────────────────────────────────────────────────

const DEFAULT_TOP: CourseEntry[] = [
  { rank: 1, name: "Intro to Python", completionRate: 94 },
  { rank: 2, name: "Data Structures", completionRate: 87 },
  { rank: 3, name: "Web Fundamentals", completionRate: 81 },
];

const DEFAULT_LEAST: CourseEntry[] = [
  { rank: 1, name: "Advanced Algorithms", completionRate: 12 },
  { rank: 2, name: "Distributed Systems", completionRate: 18 },
  { rank: 3, name: "Compiler Design", completionRate: 23 },
];

export default function CourseCompletionCard({
  title = "Course Completion",
  subtitle = "Top 3 most & least completed courses",
  topCompleted = DEFAULT_TOP,
  leastCompleted = DEFAULT_LEAST,
  loading = false,
}: CourseCompletionCardProps) {
  return (
    <Card
      withBorder
      padding="lg"
      radius="md"
      className="keywords-card course-completion-card"
      shadow="xs"
    >
      <div className="card-header">
        <h2 className="card-title">{title}</h2>
        <p className="card-subtitle">{subtitle}</p>
      </div>

      {loading ? (
        <div className="course-completion-card__loading">Loading…</div>
      ) : (
        <div className="course-sections">
          <CourseSection
            heading="Most Completed"
            icon="🏆"
            courses={topCompleted}
            variant="top"
          />
          <div className="course-sections__divider" />
          <CourseSection
            heading="Least Completed"
            icon="⚠️"
            courses={leastCompleted}
            variant="least"
          />
        </div>
      )}
    </Card>
  );
}