import { STAGE_LABELS, type Customer } from "../types/customer";

interface Props {
  customers: Customer[];
  onAdd: () => void;
  onEdit: (customer: Customer) => void;
  onDelete: (id: string) => void;
}

export function CustomerTable({ customers, onAdd, onEdit, onDelete }: Props) {
  return (
    <section aria-label="Customers">
      <button onClick={onAdd}>Add customer</button>
      {customers.length === 0 ? (
        <p>No customers yet.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Company</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Stage</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {customers.map((customer) => (
              <tr key={customer.id}>
                <td>{customer.name}</td>
                <td>{customer.company}</td>
                <td>{customer.email}</td>
                <td>{customer.phone}</td>
                <td>{STAGE_LABELS[customer.stage]}</td>
                <td>
                  <button onClick={() => onEdit(customer)}>Edit</button>
                  <button
                    onClick={() => {
                      if (window.confirm("Delete this customer?")) onDelete(customer.id);
                    }}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
