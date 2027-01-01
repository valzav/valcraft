import { useState } from "react";
import { STAGES, STAGE_LABELS, type Customer, type Stage } from "../types/customer";
import { CustomerCard } from "./CustomerCard";

interface Props {
  customers: Customer[];
  onMove: (id: string, stage: Stage) => void;
}

export function KanbanBoard({ customers, onMove }: Props) {
  // The id of the card that the user drags, between its drag start and its drop.
  const [dragged, setDragged] = useState<string | null>(null);

  function drop(stage: Stage) {
    if (dragged !== null) onMove(dragged, stage);
    setDragged(null);
  }

  return (
    <section aria-label="Pipeline" className="board">
      {STAGES.map((stage) => {
        const items = customers.filter((customer) => customer.stage === stage);
        return (
          <div
            key={stage}
            role="group"
            aria-label={STAGE_LABELS[stage]}
            className="column"
            onDragOver={(event) => event.preventDefault()}
            onDrop={() => drop(stage)}
          >
            <h2>
              {STAGE_LABELS[stage]} ({items.length})
            </h2>
            {items.length === 0 ? (
              <p>No customers</p>
            ) : (
              <ul>
                {items.map((customer) => (
                  <CustomerCard key={customer.id} customer={customer} onDragStart={setDragged} />
                ))}
              </ul>
            )}
          </div>
        );
      })}
    </section>
  );
}
