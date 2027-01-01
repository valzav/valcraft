import { useState, type FormEvent } from "react";
import { STAGES, STAGE_LABELS, type Customer, type CustomerFields, type Stage } from "../types/customer";

interface Props {
  customer?: Customer;
  onSubmit: (input: CustomerFields) => void;
  onCancel: () => void;
}

const EMPTY: CustomerFields = { name: "", company: "", email: "", phone: "", stage: "prospect" };

const TEXT_FIELDS = [
  ["name", "Name"],
  ["company", "Company"],
  ["email", "Email"],
  ["phone", "Phone"],
] as const;

export function CustomerForm({ customer, onSubmit, onCancel }: Props) {
  const [draft, setDraft] = useState<CustomerFields>(customer ?? EMPTY);
  const title = customer ? "Edit customer" : "Add customer";

  function submit(event: FormEvent) {
    event.preventDefault();
    const { name, company, email, phone, stage } = draft;
    onSubmit({ name, company, email, phone, stage });
  }

  return (
    <div role="dialog" aria-label={title} className="dialog">
      <form onSubmit={submit}>
        <h2>{title}</h2>
        {TEXT_FIELDS.map(([field, label]) => (
          <label key={field}>
            {label}
            <input
              value={draft[field]}
              onChange={(event) => setDraft({ ...draft, [field]: event.target.value })}
            />
          </label>
        ))}
        <label>
          Stage
          <select
            value={draft.stage}
            onChange={(event) => setDraft({ ...draft, stage: event.target.value as Stage })}
          >
            {STAGES.map((stage) => (
              <option key={stage} value={stage}>
                {STAGE_LABELS[stage]}
              </option>
            ))}
          </select>
        </label>
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
        <button type="submit">Save</button>
      </form>
    </div>
  );
}
