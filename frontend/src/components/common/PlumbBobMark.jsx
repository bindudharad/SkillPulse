/* Signature Plumbline-inspired precision plumb-bob SVG mark */
export default function PlumbBobMark({ size = 34, swinging = false, lineHeight = 22, topBar = false }) {
  return (
    <svg
      width={size}
      height={size + lineHeight}
      viewBox={`0 0 36 ${36 + lineHeight}`}
      fill="none"
      className={swinging ? "plumb-swing" : undefined}
      aria-hidden="true"
    >
      {topBar && (
        <line
          x1="7"
          y1="2"
          x2="29"
          y2="2"
          stroke="#9b9aa1"
          strokeWidth="2.2"
          strokeLinecap="round"
        />
      )}
      <line
        x1="18"
        y1={topBar ? 2 : 0}
        x2="18"
        y2={lineHeight + 6}
        stroke="#8b82f0"
        strokeWidth="2"
        strokeDasharray={topBar ? undefined : "3 3"}
      />
      <polygon
        points={`18,${lineHeight + 6} 29,${lineHeight + 17} 18,${lineHeight + 33} 7,${lineHeight + 17}`}
        fill="#4b3fd1"
        stroke="#766ae8"
        strokeWidth="1.1"
      />
      <polygon
        points={`18,${lineHeight + 6} 29,${lineHeight + 17} 18,${lineHeight + 33}`}
        fill="#ffffff"
        fillOpacity="0.16"
      />
    </svg>
  );
}
