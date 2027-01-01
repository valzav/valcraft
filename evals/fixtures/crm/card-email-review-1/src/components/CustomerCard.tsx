import type { Customer } from "../types/customer";

interface Props {
  customer: Customer;
  onDragStart: (id: string) => void;
}

export function CustomerCard({ customer, onDragStart }: Props) {
  // A long address may break before its domain, so that it does not widen the column.
  const [mailbox, domain = ""] = customer.email.split("@");
  return (
    <li draggable onDragStart={() => onDragStart(customer.id)} className="card">
      <strong>{customer.name}</strong>
      <span>{customer.company}</span>
      <span className="card-email">
        {mailbox}
        <wbr />@{domain.toLowerCase()}
      </span>
    </li>
  );
}
