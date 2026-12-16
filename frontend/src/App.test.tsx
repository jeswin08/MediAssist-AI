// @vitest-environment jsdom
import { afterEach, test, expect, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import Auth from "./pages/Auth";
import Chat from "./pages/Chat";
import Visits from "./pages/Visits";
import { ProtectedRoute } from "./features/auth/context";
import { api } from "./api";
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});
function mount(ui: React.ReactNode) {
  render(
    <MemoryRouter>
      <QueryClientProvider client={new QueryClient()}>{ui}</QueryClientProvider>
    </MemoryRouter>,
  );
}
test("login validation", async () => {
  mount(<Auth />);
  await userEvent.click(screen.getByRole("button"));
  expect(await screen.findAllByRole("alert")).toHaveLength(2);
});
test("guest redirect", () => {
  mount(
    <Routes>
      <Route path="/" element={<ProtectedRoute />} />
      <Route path="/login" element={<p>Login</p>} />
    </Routes>,
  );
  screen.getByText("Login");
});
test("insufficient sources", async () => {
  vi.spyOn(api, "sendMessage").mockResolvedValue({
    answer: "Unknown",
    citations: [],
    confidence: "insufficient_sources",
    disclaimer: "Demo",
  });
  mount(<Chat />);
  await userEvent.type(screen.getByLabelText("Question"), "test{Enter}");
  await screen.findByText(/Insufficient sources/);
});
test("draft requires approval", async () => {
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  const department = {
    id: "1",
    name: "ENT",
    description: "Ear",
    source_url: "https://example.org/",
    source_title: "Directory",
  };
  const visit = {
    department,
    id: "a",
    preferred_date: "2099-01-01",
    time_window: "Morning",
    reason: "Visit",
    created_at: "",
  };
  vi.spyOn(api, "searchDepartments").mockResolvedValue([department]);
  vi.spyOn(api, "listAppointments").mockResolvedValue([]);
  vi.spyOn(api, "createAppointmentDraft").mockResolvedValue({
    ...visit,
    status: "draft",
  });
  const approve = vi
    .spyOn(api, "approveAppointment")
    .mockResolvedValue({ ...visit, status: "approved" });
  mount(<Visits />);
  await userEvent.selectOptions(
    await screen.findByRole("combobox", { name: "Department" }),
    "1",
  );
  fireEvent.change(screen.getByLabelText("Preferred date"), {
    target: { value: visit.preferred_date },
  });
  await userEvent.type(screen.getByLabelText("Reason"), "Visit");
  await userEvent.click(screen.getByText("Create draft"));
  const button = await screen.findByText("Approve and submit");
  expect(approve).not.toHaveBeenCalled();
  await userEvent.click(button);
  expect(approve).toHaveBeenCalledWith("a");
});

test("proposal requires review and preserves department", async () => {
  const create = vi.spyOn(api, "createAppointmentDraft");
  vi.spyOn(api, "sendMessage").mockResolvedValue({
    answer: "ENT",
    route: "appointment_help",
    citations: [],
    disclaimer: "Demo",
    confidence: "grounded",
    proposed_action: {
      department: "ENT",
      department_id: "12",
      reason: "General visit",
      status: "draft",
    },
  });
  mount(<Chat />);
  await userEvent.type(screen.getByLabelText("Question"), "Book ENT{Enter}");
  const link = await screen.findByRole("link", {
    name: "Review and create draft",
  });
  expect(link.getAttribute("href")).toBe("/app/appointments?department=12");
  expect(create).not.toHaveBeenCalled();
});
test("chat supplies at most six prior turns", async () => {
  const send = vi
    .spyOn(api, "sendMessage")
    .mockResolvedValue({
      answer: "Answer",
      citations: [],
      confidence: "grounded",
      disclaimer: "Demo",
    });
  mount(<Chat />);
  for (let i = 0; i < 5; i++) {
    await userEvent.type(
      screen.getByLabelText("Question"),
      "Question" + i + "{Enter}",
    );
    await screen.findByText("Question" + i);
  }
  const turns = send.mock.calls[4][1];
  expect(turns).toHaveLength(6);
  expect(turns?.[0].content).toBe("Question1");
});
test("unsupported browser hides microphone and speech", () => {
  mount(<Chat />);
  expect(screen.queryByLabelText("Dictate question")).toBeNull();
  expect(screen.queryByLabelText("Read aloud")).toBeNull();
});
