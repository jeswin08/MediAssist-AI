import type {
  Appointment,
  AuthResponse,
  ChatResponse,
  Department,
  Draft,
  KnowledgeSource,
  Report,
  Source,
  UsageLogEntry,
  UsageStats,
  User,
} from "../types";
import { MockApiClient } from "./mock";
export type Credentials = { email: string; password: string };
export interface ApiClient {
  login: (data: Credentials) => Promise<AuthResponse>;
  register: (data: Credentials & { name: string }) => Promise<AuthResponse>;
  me: () => Promise<User>;
  sendMessage: (message: string) => Promise<ChatResponse>;
  uploadReport: (file: File) => Promise<Report>;
  getReports: () => Promise<Report[]>;
  getReport: (id: string) => Promise<Report>;
  searchDepartments: (q: string) => Promise<Department[]>;
  createAppointmentDraft: (data: Draft) => Promise<Appointment>;
  approveAppointment: (id: string) => Promise<Appointment>;
  cancelAppointment: (id: string) => Promise<Appointment>;
  listAppointments: () => Promise<Appointment[]>;
  listSources: () => Promise<KnowledgeSource[]>;
  addSource: (data: Source) => Promise<KnowledgeSource>;
  deleteSource: (id: string) => Promise<void>;
  getUsage: () => Promise<UsageStats>;
  getUsageLog: (page: number, confidence: string) => Promise<UsageLogEntry[]>;
}
export let token = sessionStorage.getItem("token");
export function remember(value: string | null) {
  token = value;
  if (value) sessionStorage.setItem("token", value);
  else sessionStorage.removeItem("token");
}
async function request<T>(
  path: string,
  data?: object,
  method = data ? "POST" : "GET",
): Promise<T> {
  const form = data instanceof FormData;
  const response = await fetch(
    (import.meta.env.VITE_API_URL || "http://localhost:8000") +
      "/api/v1/" +
      path,
    {
      method,
      headers: {
        ...(token ? { Authorization: "Bearer " + token } : {}),
        ...(!form && data ? { "Content-Type": "application/json" } : {}),
      },
      body: form ? data : JSON.stringify(data),
    },
  );
  if (!response.ok) {
    const { detail } = await response.json();
    throw Error(
      typeof detail === "string" ? detail : "Check the entered values.",
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
const real: ApiClient = {
  login: (d) => request("auth/login", d),
  register: (d) => request("auth/register", d),
  me: () => request("auth/me"),
  sendMessage: (message) => request("chat", { message }),
  uploadReport: (file) => {
    const d = new FormData();
    d.append("file", file);
    return request("reports", d);
  },
  getReports: () => request("reports"),
  getReport: (id) => request("reports/" + id),
  searchDepartments: (q) =>
    request("departments/search?q=" + encodeURIComponent(q)),
  createAppointmentDraft: (d) => request("appointments", d),
  approveAppointment: (id) => request("appointments/" + id + "/approve", {}),
  cancelAppointment: (id) => request("appointments/" + id + "/cancel", {}),
  listAppointments: () => request("appointments"),
  listSources: () => request("admin/sources"),
  addSource: (d) => request("admin/sources", d),
  deleteSource: (id) => request("admin/sources/" + id, undefined, "DELETE"),
  getUsage: () => request("admin/usage/stats"),
  getUsageLog: (p, c) =>
    request(
      "admin/usage/log?page=" +
        p +
        "&page_size=10&confidence=" +
        encodeURIComponent(c),
    ),
};
export const api: ApiClient =
  import.meta.env.VITE_USE_MOCK === "false" ? real : new MockApiClient();
