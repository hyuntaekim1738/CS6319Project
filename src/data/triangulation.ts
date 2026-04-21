import type { TriangulationScenario } from '../types'

export const triangulationScenario: TriangulationScenario = {
	title: 'Monotone polygon triangulation (sweep)',
	boundary: [
		{ x: 6, y: 105 },
		{ x: 140, y: 265 },
		{ x: 254, y: 334 },
		{ x: 303, y: 209 },
		{ x: 373, y: 239 },
		{ x: 231, y: 73 },
		{ x: 154, y: 219 },
	],
	steps: [
		{
			event: "Start sweep",
			detail: "Sweep starts after the first two vertices are pushed; stack initialisation.",
			sweepX: 140.0,
			diagonals: [],
			stackPoints: ["v0", "v1"],
		},
		{
			event: "Opposite chain",
			detail: "Reached opposite chain. Drained stack and added diagonals.",
			sweepX: 154.0,
			diagonals: [[{"x": 154, "y": 219}, {"x": 140, "y": 265}]],
			stackPoints: ["v1", "v6"],
		},
		{
			event: "Push chain",
			detail: "Consecutive vertices on same chain are pushed onto the stack.",
			sweepX: 231.0,
			diagonals: [[{"x": 154, "y": 219}, {"x": 140, "y": 265}], [{"x": 231, "y": 73}, {"x": 140, "y": 265}]],
			stackPoints: ["v1", "v5"],
		},
		{
			event: "Opposite chain",
			detail: "Reached opposite chain. Drained stack and added diagonals.",
			sweepX: 254.0,
			diagonals: [[{"x": 154, "y": 219}, {"x": 140, "y": 265}], [{"x": 231, "y": 73}, {"x": 140, "y": 265}], [{"x": 254, "y": 334}, {"x": 231, "y": 73}]],
			stackPoints: ["v5", "v2"],
		},
		{
			event: "Push chain",
			detail: "Consecutive vertices on same chain are pushed onto the stack.",
			sweepX: 303.0,
			diagonals: [[{"x": 154, "y": 219}, {"x": 140, "y": 265}], [{"x": 231, "y": 73}, {"x": 140, "y": 265}], [{"x": 254, "y": 334}, {"x": 231, "y": 73}], [{"x": 303, "y": 209}, {"x": 231, "y": 73}]],
			stackPoints: ["v5", "v3"],
		},
		{
			event: "End vertex",
			detail: "All vertices popped from S.",
			sweepX: 373.0,
			diagonals: [[{"x": 154, "y": 219}, {"x": 140, "y": 265}], [{"x": 231, "y": 73}, {"x": 140, "y": 265}], [{"x": 254, "y": 334}, {"x": 231, "y": 73}], [{"x": 303, "y": 209}, {"x": 231, "y": 73}]],
			stackPoints: [],
		},
		{
			event: "Sweep complete",
			detail: "All events processed.",
			sweepX: 377.0,
			diagonals: [[{"x": 154, "y": 219}, {"x": 140, "y": 265}], [{"x": 231, "y": 73}, {"x": 140, "y": 265}], [{"x": 254, "y": 334}, {"x": 231, "y": 73}], [{"x": 303, "y": 209}, {"x": 231, "y": 73}]],
			stackPoints: [],
		},
	],
}