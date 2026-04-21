import type { TriangulationScenario, TriangulationStep } from '../types'
import { VIEW } from '../types'

type Props = {
  scenario: TriangulationScenario
  step: TriangulationStep
}

function boundaryPath(pts: { x: number; y: number }[]) {
  if (pts.length === 0) return ''
  const [p0, ...rest] = pts
  return (
    `M ${p0.x} ${p0.y}` +
    rest.map((p) => ` L ${p.x} ${p.y}`).join('') +
    ' Z'
  )
}

export function TriangulationViz({ scenario, step }: Props) {
  const { w, h } = VIEW
  const transformY = (y: number) => h - y
  const transformedBoundary = scenario.boundary.map((p) => ({ x: p.x, y: transformY(p.y) }))
  const d = boundaryPath(transformedBoundary)

  return (
    <svg className="viz-svg" viewBox={`0 0 ${w} ${h}`} width="100%" height="auto" role="img">
      <rect x={0} y={0} width={w} height={h} className="viz-bg" />
      <path d={d} className="viz-poly viz-poly-soft" />

      <path d={d} className="viz-poly-outline" />

      {step.diagonals.map(([u, v], i) => (
        <line key={`d-${i}`} className="viz-diag" x1={u.x} y1={transformY(u.y)} x2={v.x} y2={transformY(v.y)} />
      ))}

      {scenario.boundary.map((p, i) => (
        <g key={i}>
          <circle cx={p.x} cy={transformY(p.y)} r={3.5} className="viz-vert" />
          <text x={p.x + 7} y={transformY(p.y) - 7} className="viz-seg-label">v{i}</text>
        </g>
      ))}

      {step.stackPoints?.map((label, i) => {
        const m = typeof label === 'string' && label.match(/^v(\d+)$/)
        if (!m) return null
        const idx = parseInt(m[1], 10)
        const b = scenario.boundary[idx]
        if (!b) return null
        return (
          <circle key={`s-${i}`} cx={b.x} cy={transformY(b.y)} r={8} className="viz-stack"/>
        )
      })}

      <line className="viz-sweep viz-sweep-vert" x1={step.sweepX} y1={8} x2={step.sweepX} y2={h - 8}/>
      <text x={step.sweepX + 6} y={20} className="viz-sweep-label">
        sweep x = {Math.round(step.sweepX)}
      </text>
    </svg>
  )
}
