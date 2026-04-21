import type { ReactNode } from 'react'
/*
This component is used to display the algorithm panel.
This is basically teh wrapper for each different algorithm visualizer.
It has the title, the steps, descriptive text, and the step buttons
*/

type Props = {
  title: string
  stepIndex: number
  stepCount: number
  event: string
  detail: string
  footer?: ReactNode
  accent: 'cyan' | 'amber' | 'violet'
  visible: boolean
  onToggleVisible: () => void
  onPrev: () => void
  onNext: () => void
  children: ReactNode
}

export function AlgorithmPanel({title, stepIndex, stepCount, event, detail, footer,accent, visible, onToggleVisible, onPrev, onNext, children,}: Props) {
  return (
    <article className={`algo-panel algo-panel-${accent}${visible ? '' : ' algo-panel-hidden'}`}>
      <header className="algo-panel-head">
        <div className="algo-panel-title-row">
          <h2 className="algo-panel-title">{title}</h2>
          <label className="algo-panel-toggle">
            <input
              type="checkbox"
              checked={visible}
              onChange={onToggleVisible}
            />
            <span>Show</span>
          </label>
        </div>
        <p className="algo-panel-step-meta">
          Step {stepIndex + 1} of {stepCount}
        </p>
      </header>

      {visible ? (
        <>
          <div className="algo-panel-canvas">{children}</div>
          <div className="algo-panel-event">
            <span className="algo-panel-event-name">{event}</span>
            <p className="algo-panel-detail">{detail}</p>
            {footer ? <div className="algo-panel-footer">{footer}</div> : null}
          </div>
          <div className="algo-panel-controls">
            <button type="button" onClick={onPrev}>
              Previous
            </button>
            <button type="button" onClick={onNext}>
              Next
            </button>
          </div>
        </>
      ) : (
        <p className="algo-panel-placeholder">Hidden - enable Show to interact.</p>
      )}
    </article>
  )
}
