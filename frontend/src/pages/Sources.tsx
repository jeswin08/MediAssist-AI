import { useToast } from "../hooks/toast";
import { useState } from "react";
import { z } from "zod";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useSources, useSave } from "../features/admin/hooks";
import {
  Input,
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
  url: z.httpUrl(),
  type: text,
});
export default function Sources() {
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
    reset();
    save.reset();
  }
  function submit(d: string | Source) {
    save.mutate(d, {
      onSuccess: () => {
        close();
        toast("Sources updated");
      },
    });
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
        <option>active</option>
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
                    <a href={s.url}>{s.title}</a>
                  </td>
                  <td>{s.publisher}</td>
                  <td>{s.type}</td>
                  <td>{s.status}</td>
                  <td>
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
      {modal && (
        <Modal
          title={modal === "add" ? "Add source" : "Delete this source?"}
          close={close}
        >
          {save.error && <Alert type="error">{save.error.message}</Alert>}
          {modal === "add" ? (
            <form className="space-y-3" onSubmit={handleSubmit(submit)}>
              {(["title", "publisher", "url", "type"] as const).map((k) => (
                <label key={k}>
                  {k}
                  <Input {...register(k)} />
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
    </Card>
  );
}
