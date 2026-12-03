export default function OrbitalRings({ paused = false }) {
  const style = paused ? { animationPlayState: "paused" } : undefined;
  return (
    <>
      <div className="ring" style={style} />
      <div className="ring r2" style={style} />
      <div className="ring r3" style={style} />
    </>
  );
}
