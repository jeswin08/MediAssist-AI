import { useState } from "react";
import { useReports, useSubmit } from "../features/reports/hooks";
import { api } from "../api";
import { useMutation } from "@tanstack/react-query";
import {
  Modal,
  Button,
  Results,
  Card,
  Alert,
  Spinner,
  Table,
} from "../components/ui";
import type { Report } from "../types";
export default function Reports() {
  const list = useReports(),
    send = useSubmit(),
    [picked, set] = useState<Report>(),
    selected = list.data?.find((r) => r.id === picked?.id) ?? picked,
    [confirm, ask] = useState(false),
    remove = useMutation({
      mutationFn: api.deleteReport,
      onSuccess: () => {
        ask(false);
        set(undefined);
        void list.refetch();
      },
    }),
    [error, fail] = useState("");
  function upload(file?: File) {
    if (!file || send.isPending) return;
    if (
      !/\.(pdf|png|jpe?g)$/i.test(file.name) ||
      !["application/pdf", "image/png", "image/jpeg"].includes(file.type) ||
      !file.size ||
      file.size > 5242880
    ) {
      fail("Choose a PDF, PNG or JPG up to 5 MB.");
      return;
    }
    fail("");
    set(undefined);
    send.mutate(file, {
      onSuccess: (r) => {
        set(r);
        void list.refetch();
      },
    });
  }
  return (
    <>
      <label
        className="block text-center p-8 border-2 border-dashed border-teal-700 rounded-xl cursor-pointer focus-within:ring"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          upload(e.dataTransfer.files[0]);
        }}
      >
        Drop or select a synthetic report · PDF, PNG, JPG up to 5 MB
        <input
          className="sr-only"
          type="file"
          accept=".pdf,.png,.jpg,.jpeg"
          onChange={(e) => {
            upload(e.target.files?.[0]);
            e.target.value = "";
          }}
        />
      </label>
      {send.isPending && <Spinner />}
      {(error || send.error) && (
        <Alert type="error">{error || send.error?.message}</Alert>
      )}
      {selected && (
        <Card>
          <h2>{selected.filename}</h2>
          <Button variant="danger" onClick={() => ask(true)}>
            Delete report
          </Button>
          {confirm && (
            <Modal title="Delete report and file?" close={() => ask(false)}>
              {remove.error && (
                <Alert type="error">{remove.error.message}</Alert>
              )}
              <Button
                variant="danger"
                loading={remove.isPending}
                onClick={() => remove.mutate(selected.id)}
              >
                Confirm deletion
              </Button>{" "}
              <Button onClick={() => ask(false)}>Keep</Button>
            </Modal>
          )}
          {selected.explanation ? (
            <>
              <Alert>{selected.explanation.notice}</Alert>
              <Table
                headers={[
                  "Test",
                  "Value",
                  "Unit",
                  "Reference range",
                  "In-range",
                  "Explanation",
                ]}
              >
                {selected.explanation.rows.map((r, i) => (
                  <tr key={i}>
                    <td>{r.test}</td>
                    <td>{r.value}</td>
                    <td>{r.unit}</td>
                    <td>{r.reference_range}</td>
                    <td>
                      {r.in_range === null
                        ? "Unknown"
                        : r.in_range
                          ? "Yes"
                          : "No"}
                    </td>
                    <td>
                      {r.explanation}
                      {r.citations?.map((c) => (
                        <details key={c.url}>
                          <summary>{c.title}</summary>
                          {c.publisher} · {c.snippet}
                        </details>
                      ))}
                    </td>
                  </tr>
                ))}
              </Table>
            </>
          ) : (
            <p>{selected.failure_reason ?? "Processing report…"}</p>
          )}
        </Card>
      )}
      <Card>
        <h2>Past reports</h2>
        <Results query={list}>
          {(rows) =>
            rows.map((r) => (
              <Button key={r.id} variant="secondary" onClick={() => set(r)}>
                {r.filename} · {r.status}
              </Button>
            ))
          }
        </Results>
      </Card>
    </>
  );
}
