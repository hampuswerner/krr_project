"""Implement your observe-represent-reason-decide-act loop."""

from __future__ import annotations

import argparse
from pathlib import Path

from simulator.simulator import ManufacturingSimulator
from student_code.src.asp_reasoner import AspReasoner
from student_code.src.digital_twin import DigitalTwin

ROOT = Path(__file__).resolve().parents[2]
STUDENT_CODE = ROOT / "student_code"

def run(scenario: Path, max_ticks: int = 60) -> dict:
    simulator = ManufacturingSimulator.from_file(scenario)
    twin = DigitalTwin(STUDENT_CODE / "ontology" / "manufacturing.ttl")
    reasoner = AspReasoner(STUDENT_CODE / "asp" / "decision.lp")
    # Initial events include job creation and machine-state sensor readings.
    # observations() consumes events; step() returns the next batch.
    observations = simulator.observations()

    query_path = STUDENT_CODE / "queries"
    query_results = {}

    for tick in range(max_ticks):
        # Read simulator.snapshot()
        snapshot = simulator.snapshot()

        # Update and reason over the RDF digital twin
        twin.update(snapshot, observations)

        # Run your SPARQL competency queries for evaluation/demonstration.
        for query_file in query_path.glob("*.rq"):
            query_results[query_file.stem] = twin.query_file(query_file)

        if simulator.is_complete():
            break

        # Translate the graph with twin.to_asp().
        facts = twin.to_asp()

        # Call reasoner.decide(...).
        reasoning_result = reasoner.decide(facts, twin)

        # Send result.actions to simulator.step(...).
        observations = simulator.step(reasoning_result.actions)
    else:
        twin.update(simulator.snapshot(), observations)
        
        for query_file in query_path.glob("*.rq"):
            query_results[query_file.stem] = twin.query_file(query_file)

    return {
        "completed": simulator.is_complete(),
        "snapshot": simulator.snapshot(),
        "query_results": query_results,
    }


def main() -> None:
    """Read command-line options and invoke the control loop you implement."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenario",
        type=Path,
        default=ROOT / "simulator" / "scenarios" / "normal_flow.json",
    )
    parser.add_argument("--max-ticks", type=int, default=60)
    args = parser.parse_args()
    print(run(args.scenario, args.max_ticks))


if __name__ == "__main__":
    main()
