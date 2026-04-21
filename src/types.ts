export type Point = { x: number; y: number }

export type StepSegment = {
  id: string
  p0: Point
  p1: Point
}

export type LineIntersectionStep = {
  event: string
  detail: string
  sweepX: number
  highlightIds: string[]
  statusOrder?: string[]
  candidatePair?: [string, string]
  showIntersection?: Point
}

export type LineIntersectionScenario = {
  title: string
  segments: StepSegment[]
  steps: LineIntersectionStep[]
}

export type MonotoneStep = {
  event: string
  detail: string
  sweepX: number
  diagonals: [Point, Point][]
  highlightIds?: string[]
  statusOrder?: string[]
}

export type MonotoneScenario = {
  title: string
  boundary: Point[]
  steps: MonotoneStep[]
}

export type TriangulationStep = {
  event: string
  detail: string
  sweepX: number
  diagonals: [Point, Point][]
  stackPoints?: string[]
}

export type TriangulationScenario = {
  title: string
  boundary: Point[]
  steps: TriangulationStep[]
}

export const VIEW = { w: 400, h: 400 } as const
