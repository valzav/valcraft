import seed from "../data/customers.json";
import type { Customer } from "../types/customer";

const KEY = "crm.customers";

export function seedCustomers(): Customer[] {
  return seed as Customer[];
}

// The first load takes the seed. Later loads restore what the browser kept.
export function loadCustomers(): Customer[] {
  const kept = localStorage.getItem(KEY);
  return kept === null ? seedCustomers() : (JSON.parse(kept) as Customer[]);
}

export function saveCustomers(customers: Customer[]): void {
  localStorage.setItem(KEY, JSON.stringify(customers));
}
