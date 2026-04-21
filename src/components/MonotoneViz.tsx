import type { MonotoneScenario, MonotoneStep } from '../types'
import { VIEW } from '../types'

type Props = {
  scenario: MonotoneScenario
  step: MonotoneStep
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

export function MonotoneViz({ scenario, step }: Props) {
  const { w, h } = VIEW
  const transformY = (y: number) => h - y
  const transformedBoundary = scenario.boundary.map((p) => ({ x: p.x, y: transformY(p.y) }))
  const d = boundaryPath(transformedBoundary)
  const activeEdges = new Set(step.statusOrder ?? [])
  const hasStatus = activeEdges.size > 0

  return (
    <svg className="viz-svg" viewBox={`0 0 ${w} ${h}`} width="100%" height="auto" role="img">
      <rect x={0} y={0} width={w} height={h} className="viz-bg" />
      <path d={d} className="viz-poly" />

      {scenario.boundary.map((u, i) => {
        const v = scenario.boundary[(i + 1) % scenario.boundary.length]
        const edgeId = `e${i}-${(i + 1) % scenario.boundary.length}`
        // this is just the logic for how we'll style the segments
        const cls = [
          'viz-seg', // base
          !hasStatus
            ? 'viz-seg-base' //if nothing important in this step, everyone gets base
            : activeEdges.has(edgeId)
              ? 'viz-seg-hi' //highlighted segment
              : 'viz-seg-dim', //diminished segment
        ].join(' ')

        return (
          <line key={edgeId} className={cls} x1={u.x} y1={transformY(u.y)} x2={v.x} y2={transformY(v.y)} />
        )
      })}

      {step.diagonals.map(([u, v], i) => (
        <line key={`d-${i}`} className="viz-diag" x1={u.x} y1={transformY(u.y)} x2={v.x} y2={transformY(v.y)} />
      ))}

      {scenario.boundary.map((p, i) => {
        const hi = step.highlightIds?.includes(`v${i}`)
        return (
          <g key={i}>
            <circle cx={p.x} cy={transformY(p.y)} r={hi ? 6 : 3.5} className={hi ? 'viz-vert viz-vert-hi' : 'viz-vert'} />
            <text x={p.x + 7} y={transformY(p.y) - 7} className={hi ? 'viz-seg-label viz-seg-label-hi' : 'viz-seg-label'}>
              v{i}
            </text>
          </g>
        )
      })}

      <line className="viz-sweep" x1={step.sweepX} y1={8} x2={step.sweepX} y2={h - 8} />
      <text x={step.sweepX + 6} y={20} className="viz-sweep-label">
        sweep x = {Math.round(step.sweepX)}
      </text>
    </svg>
  )
}
