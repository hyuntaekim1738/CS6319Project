import type { LineIntersectionScenario, LineIntersectionStep } from '../types'
import { VIEW } from '../types'

/* 
VIsualizer for the line intersection algo. Doesn't run the logic but visualizes the step.
*/
type Props = {
  scenario: LineIntersectionScenario
  step: LineIntersectionStep
}

export function LineIntersectionViz({ scenario, step }: Props) {
  const { w, h } = VIEW
  const hasFocus =
    step.highlightIds.length > 0 ||
    Boolean(step.candidatePair) ||
    Boolean(step.showIntersection)

  // svg is topleft origin so invert the y's so that it shows the right way
  const transformY = (y: number) => h - y

  return (
    <svg className="viz-svg" viewBox={`0 0 ${w} ${h}`} width="100%" height="auto" role="img">
      <rect x={0} y={0} width={w} height={h} className="viz-bg" />
      {scenario.segments.map((s) => {
        const isHi = step.highlightIds.includes(s.id)
        const isCand = step.candidatePair?.[0] === s.id || step.candidatePair?.[1] === s.id
        // this is just the logic for how we'll style the segments
        const cls = [
          'viz-seg', // base
          !hasFocus
            ? 'viz-seg-base' //if nothing important in this step, everyone gets base
            : isHi || isCand
              ? 'viz-seg-hi' //highlighted segment
              : 'viz-seg-dim', //diminished segment
          isCand ? 'viz-seg-cand' : '', //candidate segment
        ].filter(Boolean).join(' ')

        return (
          <line key={s.id} className={cls} x1={s.p0.x} y1={transformY(s.p0.y)} x2={s.p1.x} y2={transformY(s.p1.y)}/>
        )
      })}

      {scenario.segments.map((s) => (
        <g key={`${s.id}-dots`}>
          <circle cx={s.p0.x} cy={transformY(s.p0.y)} r={3.5} className="viz-pt" />
          <circle cx={s.p1.x} cy={transformY(s.p1.y)} r={3.5} className="viz-pt" />
        </g>
      ))}

      {scenario.segments.map((s) => {
        //so that i can put segment laberl in the middle
        const midX = (s.p0.x + s.p1.x) / 2
        const midY = (s.p0.y + s.p1.y) / 2
        const isHi = step.highlightIds.includes(s.id)
        const isCand = step.candidatePair?.[0] === s.id || step.candidatePair?.[1] === s.id
        
        return (
          <text key={`${s.id}-label`} x={midX} y={transformY(midY) - 8} className={`viz-seg-label ${isHi || isCand ? 'viz-seg-label-hi' : ''}`} textAnchor="middle" dominantBaseline="middle">
            {s.id}
          </text>
        )
      })}

      {step.showIntersection ? (
        <circle cx={step.showIntersection.x} cy={transformY(step.showIntersection.y)} r={7} className="viz-hit"/>
      ) : null}

      <line className="viz-sweep" x1={step.sweepX} y1={8} x2={step.sweepX} y2={h - 8}/>
      <text x={step.sweepX + 6} y={20} className="viz-sweep-label">
        sweep x = {Math.round(step.sweepX)}
      </text>
    </svg>
  )
}
