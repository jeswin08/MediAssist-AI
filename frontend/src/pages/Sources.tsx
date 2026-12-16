import { api } from "../api";
import { useQuery } from "@tanstack/react-query";
import { useToast } from "../hooks/toast";
import { useState } from "react";
import { z } from "zod";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useSources, useSave } from "../features/admin/hooks";
import {
  Input,
  Badge,
  Select,
  Results,
  Table,
  Button,
  Card,
  Modal,
  Alert,
  EmptyState,
} from "../components/ui";
import type { Source } from "../types";
const text = z.string().trim().min(1);
const schema = z.object({
  title: text,
  publisher: text,
  url: z.union([z.httpUrl(), z.literal("")]),
  type: z.string().optional(),
});
export default function Sources() {
  const audit = useQuery({ queryKey: ["audit"], queryFn: api.audit });
  const [file, selectFile] = useState<File>();
  const [q, search] = useState(""),
    [status, filter] = useState(""),
    [modal, set] = useState(""),
    list = useSources(),
    save = useSave(),
    toast = useToast();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({ resolver: zodResolver(schema) });
  function close() {
    set("");
    selectFile(undefined);
    reset();
    save.reset();
  }
  function submit(d: string | Omit<Source, "type">) {
    save.mutate(
      typeof d === "string" ? d : { ...d, type: file ? "File" : "Web", file },
      {
        onSuccess: () => {
          close();
          toast("Sources updated");
        },
      },
    );
  }
  return (
    <Card>
      <Input
        aria-label="Search"
        placeholder="Search title or publisher"
        onChange={(e) => search(e.target.value.toLowerCase())}
      />
      <Select aria-label="Status" onChange={(e) => filter(e.target.value)}>
        <option value="">All statuses</option>
        <option>indexed</option>
        <option>failed</option>
        <option>pending</option>
      </Select>
      <Button onClick={() => set("add")}>Add source</Button>
      <Results query={list}>
        {(rows) => {
          const visible = rows.filter(
            (s) =>
              (!status || s.status === status) &&
              (s.title + s.publisher).toLowerCase().includes(q),
          );
          return visible.length ? (
            <Table
              headers={["Title", "Publisher", "Type", "Status", "Actions"]}
            >
              {visible.map((s) => (
                <tr key={s.id}>
                  <td>
                    <a href={s.url.startsWith("local:") ? undefined : s.url}>
                      {s.title}
                    </a>
                  </td>
                  <td>{s.publisher}</td>
                  <td>{s.type}</td>
                  <td>
                    <Badge>{s.status}</Badge> · {s.chunk_count} chunks{" "}
                    {s.failure_reason}
                  </td>
                  <td>
                    <Button
                      disabled={s.status === "pending" || save.isPending}
                      onClick={() => save.mutate({ reindex: s.id })}
                    >
                      Reindex
                    </Button>{" "}
                    <Button variant="danger" onClick={() => set(s.id)}>
                      Delete
                    </Button>
                  </td>
                </tr>
              ))}
            </Table>
          ) : (
            <EmptyState>No matching sources.</EmptyState>
          );
        }}
      </Results>
      {!modal && save.error && <Alert type="error">{save.error.message}</Alert>}
      {modal && (
        <Modal
          title={modal === "add" ? "Add source" : "Delete this source?"}
          close={close}
        >
          {save.error && <Alert type="error">{save.error.message}</Alert>}
          {modal === "add" ? (
            <form className="space-y-3" onSubmit={handleSubmit(submit)}>
              <label>
                Document instead of URL
                <Input
                  type="file"
                  accept=".pdf,.txt,.md"
                  onChange={(e) => selectFile(e.target.files?.[0])}
                />
              </label>
              {(["title", "publisher", "url"] as const).map((k) => (
                <label key={k}>
                  {k}
                  <Input
                    required={k !== "url" || !file}
                    readOnly={k === "url" && !!file}
                    {...register(k)}
                  />
                  {errors[k]?.message}
                </label>
              ))}
              <Button loading={save.isPending}>Save</Button>
            </form>
          ) : (
            <Button
              variant="danger"
              loading={save.isPending}
              onClick={() => submit(modal)}
            >
              Confirm deletion
            </Button>
          )}{" "}
          <Button variant="secondary" onClick={close}>
            Cancel
          </Button>
        </Modal>
      )}
      <details>
        <summary>Source audit history</summary>
        <Results query={audit}>
          {(rows) =>
            rows.map((r) => (
              <p key={r.id} className="break-words">
                {new Date(r.created_at).toLocaleString()} · {r.action} ·{" "}
                {r.source_id} · {r.actor ?? "Deleted account"}
              </p>
            ))
          }
        </Results>
      </details>
    </Card>
  );
}
