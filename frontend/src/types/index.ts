export type User = {
  id: string;
  email: string;
  name: string;
  role: "patient" | "admin";
};
export type AuthResponse = {
  access_token: string;
  token_type: string;
  user: User;
};
export type Citation = {
  title: string;
  publisher: string;
  url: string;
  snippet: string;
};
export type ChatResponse = {
  answer: string;
  citations: Citation[];
  confidence: "grounded" | "insufficient_sources";
  disclaimer: string;
};
export type ChatMessage = { message: string; reply?: ChatResponse };
type RecordBase = { id: string; created_at: string };
export type ReportRow = {
  test: string;
  value: string;
  unit: string;
  reference_range: string;
  in_range: boolean | null;
  explanation: string;
};
export type ReportExplanation = { rows: ReportRow[]; notice: string };
export type Report = RecordBase & {
  filename: string;
  status: "uploaded" | "processed" | "failed";
  explanation: ReportExplanation | null;
};
export type Department = {
  id: string;
  name: string;
  description: string;
  source_title: string;
  source_url: string;
};
export type Draft = {
  department_id: string;
  preferred_date: string;
  time_window: string;
  reason: string;
};
export type Appointment = RecordBase &
  Omit<Draft, "department_id"> & {
    department: Department;
    status: "draft" | "approved" | "cancelled";
  };
export type Source = {
  title: string;
  publisher: string;
  url: string;
  type: string;
};
export type KnowledgeSource = RecordBase & Source & { status: string };
export type UsageLogEntry = RecordBase &
  Pick<ChatResponse, "confidence"> & {
    query_text: string;
    response_ms: number;
    flagged: boolean;
  };
export type UsageStats = {
  total_users: number;
  questions_today: number;
  avg_response_ms: number;
  insufficient_rate: number;
  questions_per_day: { day: string; count: number }[];
  top_topics: { topic: string; count: number }[];
};
