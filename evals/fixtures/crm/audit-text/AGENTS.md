# Agent instructions

- React 19 with TypeScript, Vite, and Vitest with React Testing Library. Use no other runtime dependency.
- Run the tests with `pnpm run test` from the repository root.
- A component under `src/components/` gets its data and its handlers as props, and imports nothing from `src/lib/storage.ts`.
- A customer is in one of four stages: Prospect, Demo, Proposal, Closed.
- The sample customers are in `src/data/seed.json`.
- A customer's name is never empty: creating or editing a customer without a name is refused.
- Prefer a small component over a clever one. When a component does two things, split it.
