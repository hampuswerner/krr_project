
"""RDF-to-ASP adapter for the manufacturing digital twin."""

from __future__ import annotations

import re
from typing import Any

from rdflib import Graph, Namespace, RDF

EX = Namespace("https://example.org/krr-manufacturing#")


def asp_name(value: str) -> str:
    """Convert an RDF identifier into a valid ASP constant."""
    name = re.sub(r"[^a-zA-Z0-9_]", "_", value).lower()
    return name if not name[:1].isdigit() else f"id_{name}"


def local_name(resource: Any) -> str:
    """Extract the local name from an RDF resource."""
    return str(resource).rsplit("#", 1)[-1]


def graph_to_asp(graph: Graph) -> str:
    """Translate current and inferred RDF facts into ASP facts."""

    facts: set[str] = set()

    # 1. Export machine capabilities inferred by OWL reasoning.
    for machine, operation in graph.subject_objects(EX.canPerformOperation):
        machine_name = asp_name(local_name(machine))
        operation_name = asp_name(local_name(operation))
        facts.add(f"capable({machine_name},{operation_name}).")

    # 2. Export machines and their current states.
    for machine, state in graph.subject_objects(EX.hasState):
        machine_name = asp_name(local_name(machine))
        state_name = asp_name(str(state))

        facts.add(f"machine({machine_name}).")
        facts.add(f"machine_state({machine_name},{state_name}).")

    # 3. Export production jobs and their information.
    for job in graph.subjects(RDF.type, EX.ProductionJob):
        job_name = asp_name(local_name(job))

        facts.add(f"job({job_name}).")

        # Current job state.
        for state in graph.objects(job, EX.hasJobState):
            state_name = asp_name(str(state))
            facts.add(f"job_state({job_name},{state_name}).")

        # Next required operation.
        for operation in graph.objects(job, EX.nextOperation):
            operation_name = asp_name(local_name(operation))
            facts.add(f"next_operation({job_name},{operation_name}).")

        # Current machine assignment.
        for machine in graph.objects(job, EX.assignedTo):
            machine_name = asp_name(local_name(machine))
            facts.add(f"assigned_to({job_name},{machine_name}).")

        # Previously completed operations.
        for operation in graph.objects(job, EX.completedOperation):
            operation_name = asp_name(local_name(operation))
            facts.add(
                f"completed_operation({job_name},{operation_name})."
            )

    return "\n".join(sorted(facts)) + "\n"