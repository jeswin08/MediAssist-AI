import { Toast } from "../../hooks/toast";
import {
  useEffect,
  useRef,
  useState,
  type ComponentProps,
  type ReactNode,
} from "react";
import clsx from "clsx";
const field =
  "block w-full rounded-lg border border-slate-400 bg-white p-3 focus:ring-2 focus:ring-teal-600";
export const Input = (p: ComponentProps<"input">) => (
  <input className={field} {...p} />
);
export const Textarea = (p: ComponentProps<"textarea">) => (
  <textarea className={field} {...p} />
);
export const Select = (p: ComponentProps<"select">) => (
  <select className={field} {...p} />
);
type Children = { children: ReactNode };
export const Card = ({ children }: Children) => (
  <section className="space-y-4 rounded-2xl bg-white border border-slate-200 p-5 shadow-sm overflow-auto">
    {children}
  </section>
);
export const Badge = ({ children }: Children) => (
  <span className="inline-block rounded-full bg-teal-100 text-teal-900 px-3 py-1 text-sm">
    {children}
  </span>
);
export const Spinner = () => (
  <span
    role="status"
    aria-label="Loading"
    className="inline-block animate-spin border-2 border-current border-t-transparent size-5 rounded-full"
  />
);
export const Skeleton = () => (
  <div role="status" className="animate-pulse bg-slate-200 p-6 rounded-xl">
    Loading…
  </div>
);
export const EmptyState = ({ children }: Children) => (
  <p className="p-4 text-slate-600">{children}</p>
);
export function Button({
  variant = "primary",
  loading,
  children,
  ...p
}: ComponentProps<"button"> & {
  loading?: boolean;
  variant?: "primary" | "danger" | "secondary";
}) {
  return (
    <button
      {...p}
      disabled={loading || p.disabled}
      className={clsx(
        "rounded-lg px-4 py-2 font-semibold cursor-pointer hover:brightness-90 disabled:opacity-60 focus-visible:ring-4 ring-blue-300",
        {
          primary: "bg-teal-800 text-white",
          danger: "bg-red-800 text-white",
          secondary: "bg-blue-100 text-blue-900",
        }[variant],
      )}
    >
      {loading && <Spinner />} {children}
    </button>
  );
}
export function Alert({
  children,
  type = "info",
}: Children & { type?: "warning" | "error" | "success" | "info" }) {
  return (
    <div
      role="alert"
      className={clsx(
        "rounded-lg p-3",
        {
          info: "bg-blue-50 text-blue-950",
          warning: "bg-amber-100 text-amber-950",
          error: "bg-red-100 text-red-900",
          success: "bg-green-100 text-green-950",
        }[type],
      )}
    >
      {children}
    </div>
  );
}
export function Modal({
  children,
  title,
  close,
}: Children & { title: string; close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current!;
    d.showModal();
    return () => d.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-modal="true"
      aria-label={title}
      onCancel={close}
      className="m-auto w-md max-w-[94vw] p-6 space-y-4 rounded-xl backdrop:bg-slate-950/50"
    >
      <h2 className="font-bold text-xl">{title}</h2>
      {children}
    </dialog>
  );
}
export function ToastProvider({ children }: Children) {
  const [msg, set] = useState("");
  useEffect(() => {
    const id = setTimeout(() => set(""), 3500);
    return () => clearTimeout(id);
  }, [msg]);
  return (
    <Toast.Provider value={set}>
      {children}
      <div role="status" className="fixed bottom-4 right-4 pointer-events-none">
        {msg && <Alert type="success">{msg}</Alert>}
      </div>
    </Toast.Provider>
  );
}
export function Results<T>({
  query,
  children,
}: {
  query: {
    data?: T[];
    isPending: boolean;
    error: Error | null;
    refetch: () => unknown;
  };
  children: (rows: T[]) => ReactNode;
}) {
  return query.isPending ? (
    <Skeleton />
  ) : query.error ? (
    <Alert type="error">
      {query.error.message}{" "}
      <Button onClick={() => query.refetch()}>Retry</Button>
    </Alert>
  ) : query.data?.length ? (
    children(query.data)
  ) : (
    <EmptyState>No results yet.</EmptyState>
  );
}
export const Table = ({
  headers,
  children,
}: Children & { headers: string[] }) => (
  <div className="overflow-auto">
    <table className="w-full text-left text-sm [&_td]:p-3 [&_th]:p-3 [&_tr]:border-b border-slate-200">
      <thead className="bg-slate-100">
        <tr>
          {headers.map((h) => (
            <th key={h}>{h}</th>
          ))}
        </tr>
      </thead>
      <tbody>{children}</tbody>
    </table>
  </div>
);
