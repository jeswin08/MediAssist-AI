import type { ApiClient, Credentials } from "./index";
import type {
  Appointment,
  Report,
  User,
  KnowledgeSource,
  Draft,
  Source,
  ChatResponse,
  UsageLogEntry,
} from "../types";
const wait = () =>
  new Promise((resolve) => setTimeout(resolve, 500 + Math.random() * 400));
const record = () => ({
  id: crypto.randomUUID(),
  created_at: new Date().toISOString(),
});
const url = "https://example.org/";
const departments = [
  "General Medicine",
  "Cardiology",
  "Dermatology",
  "Neurology",
  "Pediatrics",
  "ENT",
].map((name, i) => ({
  id: String(i),
  name,
  description: [
    "General health questions",
    "Heart and circulation",
    "Skin and hair",
    "Brain and nerves",
    "Children’s health",
    "Ear, nose and throat",
  ][i],
  source_title: "Sample directory",
  source_url: url,
}));
const users: User[] = ["patient", "admin"].map((id) => ({
  id,
  name: id === "admin" ? "Alex" : "Sam",
  email: id + "@example.com",
  role: id === "admin" ? "admin" : "patient",
}));
function current(): User {
  const id = sessionStorage.getItem("token");
  const user = users.find((u) => u.id === id);
  if (!user) throw Error("Sign in again");
  return user;
}
const auth = (user: User) => ({
  user,
  access_token: user.id,
  token_type: "bearer",
});
const logs: UsageLogEntry[] = Array.from({ length: 35 }, (_, i) => ({
  ...record(),
  query_text: "Where can I find " + departments[i % 6].name + "?",
  confidence: i % 4 ? "grounded" : "insufficient_sources",
  response_ms: 210 + i,
  flagged: false,
}));
export class MockApiClient implements ApiClient {
  audit = async () => [];
  exportData = async () => ({
    profile: current(),
    reports: await this.getReports(),
    appointments: await this.listAppointments(),
  });
  erase = async () => {
    const user = current();
    this.reports.delete(user.id);
    this.visits.delete(user.id);
    users.splice(users.indexOf(user), 1);
  };
  private reports = new Map<string, Report[]>();
  private visits = new Map<string, Appointment[]>();
  private sources: KnowledgeSource[] = departments.map((d) => ({
    ...record(),
    title: d.name,
    publisher: "Sample directory",
    url,
    type: "Web",
    chunk_count: 1,
    status: "indexed",
  }));
  login = async ({ email }: Credentials) => {
    await wait();
    const user = users.find((u) => u.email === email);
    if (!user) throw Error("Invalid credentials");
    return auth(user);
  };
  register = async ({ email, name }: Credentials & { name: string }) => {
    await wait();
    if (users.some((u) => u.email === email))
      throw Error("Email already registered");
    const user: User = {
      id: crypto.randomUUID(),
      email,
      name,
      role: "patient",
    };
    users.push(user);
    return auth(user);
  };
  me = async () => {
    await wait();
    return current();
  };
  sendMessage = async (message: string): Promise<ChatResponse> => {
    await wait();
    const supported =
      /appointment|report/i.test(message) && Math.random() > 0.15;
    return {
      confidence: supported ? "grounded" : "insufficient_sources",
      answer: supported
        ? "Open Reports to upload a file or Appointments to review a draft before submission."
        : "Insufficient information in the sample sources.",
      citations: supported
        ? [
            {
              title: "Patient guide",
              publisher: "Demo clinic",
              snippet:
                "Uploads and appointment drafts are available from the sidebar.",
              url,
            },
          ]
        : [],
      disclaimer: "Sample answer only.",
    };
  };
  deleteReport = async (id: string) => {
    this.reports.set(
      current().id,
      (await this.getReports()).filter((r) => r.id !== id),
    );
  };
  getReports = async () => {
    await wait();
    return this.reports.get(current().id) ?? [];
  };
  getReport = async (id: string) =>
    (await this.getReports()).find((r) => r.id === id)!;
  uploadReport = async (file: File) => {
    const owner = current().id;
    const rows = await this.getReports();
    const report: Report = {
      ...record(),
      filename: file.name,
      status: "processed",
      explanation: {
        notice: "This is not a diagnosis. Discuss results with your doctor.",
        rows: [
          {
            test: "Hemoglobin",
            unit: "g/dL",
            value: "14",
            reference_range: "12–16",
            in_range: true,
            explanation: "Synthetic example within the sample range.",
          },
        ],
      },
    };
    this.reports.set(owner, [report, ...rows]);
    return report;
  };
  searchDepartments = async (q: string) => {
    await wait();
    return departments.filter((d) =>
      (d.name + " " + d.description).toLowerCase().includes(q.toLowerCase()),
    );
  };
  listAppointments = async () => {
    await wait();
    return this.visits.get(current().id) ?? [];
  };
  createAppointmentDraft = async ({ department_id, ...data }: Draft) => {
    const id = current().id;
    const rows = await this.listAppointments();
    const a: Appointment = {
      ...record(),
      ...data,
      department: departments.find((d) => d.id === department_id)!,
      status: "draft",
    };
    this.visits.set(id, [a, ...rows]);
    return a;
  };
  private change = async (id: string, status: Appointment["status"]) => {
    const rows = await this.listAppointments();
    const a = rows.find((x) => x.id === id);
    if (!a || a.status === "cancelled" || a.status === status)
      throw Error("Invalid transition");
    a.status = status;
    return { ...a };
  };
  approveAppointment = (id: string) => this.change(id, "approved");
  cancelAppointment = (id: string) => this.change(id, "cancelled");
  listSources = async () => {
    await wait();
    return [...this.sources];
  };
  addSource = async (data: Source) => {
    await wait();
    const source = { ...record(), ...data, chunk_count: 1, status: "indexed" };
    this.sources.unshift(source);
    return source;
  };
  reindex = async (id: string) => {
    await wait();
    return this.sources.find((s) => s.id === id)!;
  };
  deleteSource = async (id: string) => {
    await wait();
    this.sources = this.sources.filter((s) => s.id !== id);
  };
  getUsage = async () => {
    await wait();
    return {
      total_users: 184,
      questions_today: 35,
      avg_response_ms: 227,
      insufficient_rate: 0.26,
      questions_per_day: [20, 17, 28, 25, 41, 32, 35].map((count, i) => ({
        day: new Date(Date.now() - (6 - i) * 86400000)
          .toISOString()
          .slice(5, 10),
        count,
      })),
      top_topics: ["Reports", "Visits", "Directory"].map((topic, i) => ({
        topic,
        count: 17 - i * 5,
      })),
    };
  };
  getUsageLog = async (page: number, c: string) => {
    await wait();
    return logs
      .filter((l) => !c || l.confidence === c)
      .slice((page - 1) * 10, page * 10);
  };
}
