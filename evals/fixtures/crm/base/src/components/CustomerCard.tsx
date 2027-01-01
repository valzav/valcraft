import type { Customer } from "../types/customer";

interface Props {
  customer: Customer;
  onDragStart: (id: string) => void;
}

export function CustomerCard({ customer, onDragStart }: Props) {
  return (
    <li draggable onDragStart={() => onDragStart(customer.id)} className="card">
      <strong>{customer.name}</strong>
      <span>{customer.company}</span>
    </li>
  );
}
