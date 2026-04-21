import { useCallback, useEffect, useRef, useState } from 'react'
import { AlgorithmPanel } from './components/AlgorithmPanel'
import { LineIntersectionViz } from './components/LineIntersectionViz'
import { MonotoneViz } from './components/MonotoneViz'
import { TriangulationViz } from './components/TriangulationViz'
import { lineIntersectionScenario } from './data/lineIntersection'
import { monotoneScenario } from './data/monotonePolygon'
import { triangulationScenario } from './data/triangulation'
import type { LineIntersectionStep, MonotoneStep, TriangulationStep } from './types'
import './App.css'

const PLAY_MS = 900

type Visibility = {
  line: boolean
  mono: boolean
  tri: boolean
}

type Indices = {
  line: number
  mono: number
  tri: number
}

export default function App() {
  const [visible, setVisible] = useState<Visibility>({line: true, mono: true, tri: true,})
  const [indices, setIndices] = useState<Indices>({line: 0, mono: 0,tri: 0,})
  const [playingAll, setPlayingAll] = useState(false)
  const playingRef = useRef(playingAll)
  playingRef.current = playingAll

  const nLine = lineIntersectionScenario.steps.length
  const nMono = monotoneScenario.steps.length
  const nTri = triangulationScenario.steps.length

  const wrap = useCallback((i: number, n: number) => ((i % n) + n) % n, [])

  const advanceAllVisible = useCallback(() => {
    setIndices((prev) => ({
      line: visible.line ? wrap(prev.line + 1, nLine) : prev.line,
      mono: visible.mono ? wrap(prev.mono + 1, nMono) : prev.mono,
      tri: visible.tri ? wrap(prev.tri + 1, nTri) : prev.tri,
    }))
  }, [visible.line, visible.mono, visible.tri, nLine, nMono, nTri, wrap])

  useEffect(() => {
    if (!playingAll) return
    const anyVisible = visible.line || visible.mono || visible.tri
    if (!anyVisible) {
      setPlayingAll(false)
      return
    }
    const id = window.setInterval(() => {
      if (!playingRef.current) return
      advanceAllVisible()
    }, PLAY_MS)
    return () => window.clearInterval(id)
  }, [playingAll, visible, advanceAllVisible])

  const lineStep = lineIntersectionScenario.steps[indices.line]
  const monoStep = monotoneScenario.steps[indices.mono]
  const triStep = triangulationScenario.steps[indices.tri]

  return (
    <div className="app">
      <header className="app-hero">
        <h1 className="app-title">Sweepline visualizations</h1>
        <p className="app-lede">
          Welcome to my CS6319 project! This is an interactive demo that visualizes sweepline algorithms!
        </p>
        <div className="app-global">
          <button type="button" className="app-play" onClick={() => setPlayingAll((p) => !p)} disabled={!visible.line && !visible.mono && !visible.tri}>
            {playingAll ? 'Pause all' : 'Play all (visible)'}
          </button>
          <span className="app-hint">
            Loops repeatedly through each step of an algorithm.
          </span>
        </div>
      </header>

      <div className="app-grid">
        <AlgorithmPanel
          title={lineIntersectionScenario.title}
          stepIndex={indices.line}
          stepCount={nLine}
          event={lineStep.event}
          detail={lineStep.detail}
          accent="cyan"
          visible={visible.line}
          onToggleVisible={() =>
            setVisible((v) => ({ ...v, line: !v.line }))
          }
          onPrev={() =>
            setIndices((s) => ({
              ...s,
              line: wrap(s.line - 1, nLine),
            }))
          }
          onNext={() =>
            setIndices((s) => ({
              ...s,
              line: wrap(s.line + 1, nLine),
            }))
          }
          footer={<LineStatus step={lineStep} />}
        >
          <LineIntersectionViz scenario={lineIntersectionScenario} step={lineStep}/>
        </AlgorithmPanel>

        <AlgorithmPanel
          title={monotoneScenario.title}
          stepIndex={indices.mono}
          stepCount={nMono}
          event={monoStep.event}
          detail={monoStep.detail}
          accent="amber"
          visible={visible.mono}
          onToggleVisible={() =>
            setVisible((v) => ({ ...v, mono: !v.mono }))
          }
          onPrev={() =>
            setIndices((s) => ({
              ...s,
              mono: wrap(s.mono - 1, nMono),
            }))
          }
          onNext={() =>
            setIndices((s) => ({
              ...s,
              mono: wrap(s.mono + 1, nMono),
            }))
          }
          footer={<MonotoneStatus step={monoStep} />}
        >
          <MonotoneViz scenario={monotoneScenario} step={monoStep} />
        </AlgorithmPanel>

        <AlgorithmPanel
          title={triangulationScenario.title}
          stepIndex={indices.tri}
          stepCount={nTri}
          event={triStep.event}
          detail={triStep.detail}
          accent="violet"
          visible={visible.tri}
          onToggleVisible={() =>
            setVisible((v) => ({ ...v, tri: !v.tri }))
          }
          onPrev={() =>
            setIndices((s) => ({
              ...s,
              tri: wrap(s.tri - 1, nTri),
            }))
          }
          onNext={() =>
            setIndices((s) => ({
              ...s,
              tri: wrap(s.tri + 1, nTri),
            }))
          }
          footer={<TriangulateStatus step={triStep} />}
        >
          <TriangulationViz scenario={triangulationScenario} step={triStep}/>
        </AlgorithmPanel>
      </div>
    </div>
  )
}
/* funcs to show all the footers */

function LineStatus({ step }: { step: LineIntersectionStep }) {
  if (!step.statusOrder?.length && !step.candidatePair) return null
  return (
    <div className="line-status">
      {step.statusOrder?.length ? (
        <p>
          <span className="line-status-label">Status along sweep (top to bottom):</span>{' '}
          {step.statusOrder.join(' * ')}
        </p>
      ) : null}
      {step.candidatePair ? (
        <p>
          <span className="line-status-label">Neighbor check:</span>{' '}
          {step.candidatePair[0]} vs {step.candidatePair[1]}
        </p>
      ) : null}
    </div>
  )
}

function MonotoneStatus({ step }: { step: MonotoneStep }) {
  if (!step.statusOrder?.length) return null
  return (
    <div className="line-status">
      <p>
        <span className="line-status-label">Status along sweep (top to bottom):</span>{' '}
        {step.statusOrder.join(' * ')}
      </p>
    </div>
  )
}

function TriangulateStatus({ step }: { step: TriangulationStep }) {
  if (!step.stackPoints?.length) return null
  return (
    <div className="line-status">
      <p>
        <span className="line-status-label">Active stack vertices:</span>{' '}
        {step.stackPoints.join(' * ')}
      </p>
    </div>
  )
}