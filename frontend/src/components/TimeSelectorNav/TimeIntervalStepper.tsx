type TimeIntervalStepperProps = {
  label: string;
  onPrevious: () => void;
  onNext: () => void;
  disableNext?: boolean;
  className?: string;
};

export default function TimeIntervalStepper({
  label,
  onPrevious,
  onNext,
  disableNext = false,
  className,
}: TimeIntervalStepperProps) {
  const rootClassName = className ? `tsn-current ${className}` : "tsn-current";

  return (
    <div className={rootClassName}>
      <button
        type="button"
        className="tsn-navBtn"
        aria-label="Previous interval"
        onClick={onPrevious}
      >
        {"<"}
      </button>
      <div className="tsn-label" title={label}>
        {label}
      </div>
      <button
        type="button"
        className="tsn-navBtn"
        aria-label="Next interval"
        onClick={onNext}
        disabled={disableNext}
      >
        {">"}
      </button>
    </div>
  );
}
