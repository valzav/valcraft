import { fireEvent, render, screen, within } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";

beforeEach(() => {
  localStorage.clear();
  vi.spyOn(window, "confirm").mockReturnValue(true);
});

function fill(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}

function addCustomer(name: string) {
  fireEvent.click(screen.getByText("Add customer"));
  fill("Name", name);
  fireEvent.click(screen.getByText("Save"));
}

function rowOf(name: string) {
  return screen.getByText(name).closest("tr")!;
}

test("the first load shows the customers of the seed", () => {
  render(<App />);
  expect(screen.getByText("John Smith")).toBeInTheDocument();
  expect(screen.getAllByRole("row")).toHaveLength(8);
});

test("creating a customer adds a row", () => {
  render(<App />);
  addCustomer("Ada Lovelace");
  expect(screen.getByText("Ada Lovelace")).toBeInTheDocument();
});

test("editing a customer replaces its fields", () => {
  render(<App />);
  fireEvent.click(within(rowOf("John Smith")).getByText("Edit"));
  fill("Name", "John Smithson");
  fireEvent.click(screen.getByText("Save"));
  expect(screen.getByText("John Smithson")).toBeInTheDocument();
  expect(screen.queryByText("John Smith")).not.toBeInTheDocument();
});

test("deleting a customer removes its row", () => {
  render(<App />);
  fireEvent.click(within(rowOf("John Smith")).getByText("Delete"));
  expect(screen.queryByText("John Smith")).not.toBeInTheDocument();
});

test("a drop on a column changes the stage, and the table shows it", () => {
  render(<App />);
  fireEvent.click(screen.getByText("Pipeline"));
  fireEvent.dragStart(screen.getByText("John Smith").closest("li")!);
  fireEvent.drop(screen.getByRole("group", { name: "Demo" }));
  expect(within(screen.getByRole("group", { name: "Demo" })).getByText("John Smith")).toBeInTheDocument();
  fireEvent.click(screen.getByText("Customers"));
  expect(within(rowOf("John Smith")).getByText("Demo")).toBeInTheDocument();
});

test("changes survive a new load", () => {
  const first = render(<App />);
  addCustomer("Ada Lovelace");
  first.unmount();
  render(<App />);
  expect(screen.getByText("Ada Lovelace")).toBeInTheDocument();
});

test("a reset returns to the seed", () => {
  render(<App />);
  addCustomer("Ada Lovelace");
  fireEvent.click(screen.getByText("Reset data"));
  expect(screen.queryByText("Ada Lovelace")).not.toBeInTheDocument();
});

test("a card of the board shows its customer's email", () => {
  render(<App />);
  fireEvent.click(screen.getByText("Pipeline"));
  const card = screen.getByText("John Smith").closest("li")!;
  expect(card).toHaveTextContent("john@acme.com");
});

test("a card of a customer whose email holds no @ still shows the board", () => {
  render(<App />);
  fireEvent.click(within(rowOf("John Smith")).getByText("Edit"));
  fill("Email", "john");
  fireEvent.click(screen.getByText("Save"));
  fireEvent.click(screen.getByText("Pipeline"));
  expect(screen.getByText("John Smith").closest("li")!).toHaveTextContent("john");
});

test("a card shows the domain of the email as it was typed", () => {
  render(<App />);
  fireEvent.click(within(rowOf("John Smith")).getByText("Edit"));
  fill("Email", "john@Acme.com");
  fireEvent.click(screen.getByText("Save"));
  fireEvent.click(screen.getByText("Pipeline"));
  expect(screen.getByText("John Smith").closest("li")!).toHaveTextContent("john@Acme.com");
});
