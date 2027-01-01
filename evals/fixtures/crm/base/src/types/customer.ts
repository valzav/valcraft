export const STAGES = ["prospect", "demo", "proposal", "closed"] as const;

export type Stage = (typeof STAGES)[number];

export const STAGE_LABELS: Record<Stage, string> = {
  prospect: "Prospect",
  demo: "Demo",
  proposal: "Proposal",
  closed: "Closed",
};

export interface Customer {
  id: string;
  name: string;
  company: string;
  email: string;
  phone: string;
  stage: Stage;
}

export type CustomerFields = Omit<Customer, "id">;
