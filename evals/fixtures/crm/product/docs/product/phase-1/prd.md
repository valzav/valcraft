# crm: product requirements

Author: Robin Park, owner of the project.

## Goal

Our sales representatives keep their customers in private spreadsheets, so nobody sees where a deal stands. crm is a very small web application that keeps the customers in one list and shows the stage of each one.

## Stakeholders

- The sales representatives, who keep their customers in it.
- Robin Park, who maintains the application.

## Requirements

1. A user can see all customers in a table, with each customer's name, company, email address, phone number, and stage.
2. A user can create, edit, and delete a customer. Deleting asks for confirmation first.
3. Each customer is in one of four stages, in this order: Prospect, Demo, Proposal, Closed.
4. A board shows the customers in one column for each stage. A user can drag a customer to another column, and the stage changes immediately after the drop.
5. The application has two views, Customers and Pipeline. Switching between them does not reload the page, and a change in one view appears immediately in the other.
6. Changes survive a page refresh. The application keeps the customers in the browser's localStorage.
7. The first load takes its customers from a JSON file in the application. A user can reset the data to that file.

## Technical limits

- The application runs entirely in the browser. It has no backend, no database, no API, and no authentication.
- React 19 with TypeScript, Vite, and Vitest with React Testing Library. No component library, no CSS framework, and no other runtime dependency.

## Not in scope

- Several users, sharing, or sync.
- Notes, tasks, or reminders on a customer.
