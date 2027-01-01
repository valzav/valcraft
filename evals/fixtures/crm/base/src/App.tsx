import { useEffect, useState } from "react";
import { CustomerForm } from "./components/CustomerForm";
import { CustomerTable } from "./components/CustomerTable";
import { KanbanBoard } from "./components/KanbanBoard";
import { loadCustomers, saveCustomers, seedCustomers } from "./lib/storage";
import type { Customer, CustomerFields, Stage } from "./types/customer";

type View = "customers" | "pipeline";

// The form is closed, open for a new customer, or open for an existing one.
type FormState = { open: false } | { open: true; customer?: Customer };

export function App() {
  const [customers, setCustomers] = useState<Customer[]>(loadCustomers);
  const [view, setView] = useState<View>("customers");
  const [form, setForm] = useState<FormState>({ open: false });

  useEffect(() => saveCustomers(customers), [customers]);

  function createCustomer(input: CustomerFields) {
    setCustomers((all) => [...all, { ...input, id: crypto.randomUUID() }]);
  }

  function updateCustomer(id: string, input: CustomerFields) {
    setCustomers((all) => all.map((c) => (c.id === id ? { ...input, id } : c)));
  }

  function deleteCustomer(id: string) {
    setCustomers((all) => all.filter((c) => c.id !== id));
  }

  function moveCustomer(id: string, stage: Stage) {
    setCustomers((all) => all.map((c) => (c.id === id ? { ...c, stage } : c)));
  }

  function submitForm(input: CustomerFields) {
    if (form.open && form.customer) updateCustomer(form.customer.id, input);
    else createCustomer(input);
    setForm({ open: false });
  }

  return (
    <main>
      <header>
        <nav aria-label="Views">
          <button aria-pressed={view === "customers"} onClick={() => setView("customers")}>
            Customers
          </button>
          <button aria-pressed={view === "pipeline"} onClick={() => setView("pipeline")}>
            Pipeline
          </button>
        </nav>
        <button onClick={() => setCustomers(seedCustomers())}>Reset data</button>
      </header>

      {view === "customers" ? (
        <CustomerTable
          customers={customers}
          onAdd={() => setForm({ open: true })}
          onEdit={(customer) => setForm({ open: true, customer })}
          onDelete={deleteCustomer}
        />
      ) : (
        <KanbanBoard customers={customers} onMove={moveCustomer} />
      )}

      {form.open && (
        <CustomerForm
          customer={form.customer}
          onSubmit={submitForm}
          onCancel={() => setForm({ open: false })}
        />
      )}
    </main>
  );
}
