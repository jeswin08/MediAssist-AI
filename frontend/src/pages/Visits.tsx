import { useToast } from "../hooks/toast";
import { useState } from "react";
import { useLocation, useSearchParams } from "react-router-dom";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useDepartments } from "../features/navigation/hooks";
import {
  useVisits,
  useSubmit,
  useTransition,
} from "../features/appointments/hooks";
import {
  Button,
  Card,
  Modal,
  Input,
  Select,
  Textarea,
  Results,
  Alert,
  Badge,
} from "../components/ui";
import type { Appointment } from "../types";
const schema = z.object({
  department_id: z.string().min(1, "Select a department"),
  preferred_date: z.iso
    .date()
    .refine(
      (d) => new Date(d + "T23:59:59") >= new Date(),
      "Choose today or later",
    ),
  time_window: z.string().min(1),
  reason: z.string().trim().min(1).max(300),
});
export default function Visits() {
  const location = useLocation();
  const [params] = useSearchParams(),
    deps = useDepartments(),
    visits = useVisits(),
    create = useSubmit(),
    change = useTransition(),
    toast = useToast();
  const [review, set] = useState<Appointment>();
  const {
    register,
    handleSubmit,
    reset,
    setFocus,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: { reason: location.state?.reason ?? "" },
  });
  function transition(a: Appointment, action: "Approve" | "Cancel" | "Edit") {
    change.mutate(
      { id: a.id, approve: action === "Approve" },
      {
        onSuccess: (r) => {
          set(undefined);
          void visits.refetch();
          toast("Request " + r.status);
          if (action === "Edit") {
            reset({
              department_id: a.department.id,
              reason: a.reason,
              preferred_date: a.preferred_date,
              time_window: a.time_window,
            });
            setFocus("reason");
          }
        },
      },
    );
  }
  const error = change.error && (
    <Alert type="error">{change.error.message}</Alert>
  );
  return (
    <>
      <Card>
        <Results query={deps}>
          {(rows) => (
            <form
              className="grid md:grid-cols-2 gap-4"
              onSubmit={handleSubmit((d) =>
                create.mutate(d, {
                  onSuccess: (a) => {
                    change.reset();
                    set(a);
                    reset();
                    void visits.refetch();
                  },
                }),
              )}
            >
              <label>
                Department
                <Select
                  defaultValue={params.get("department") ?? ""}
                  {...register("department_id")}
                >
                  <option value="">Select department</option>
                  {rows.map((d) => (
                    <option value={d.id} key={d.id}>
                      {d.name}
                    </option>
                  ))}
                </Select>
              </label>
              <label>
                Preferred date
                <Input type="date" {...register("preferred_date")} />
              </label>
              <label>
                Time window
                <Select {...register("time_window")}>
                  <option>Morning</option>
                  <option>Afternoon</option>
                </Select>
              </label>
              <label>
                Reason
                <Textarea {...register("reason")} />
              </label>
              {Object.entries(errors).map(([k, e]) => (
                <Alert key={k} type="error">
                  {k} {e.message}
                </Alert>
              ))}
              <Button loading={create.isPending}>Create draft</Button>
              {create.error && (
                <Alert type="error">{create.error.message}</Alert>
              )}
            </form>
          )}
        </Results>
      </Card>
      {review ? (
        <Modal title="Review appointment" close={() => set(undefined)}>
          <p>
            {review.department.name} · {review.preferred_date} ·{" "}
            {review.time_window}
          </p>
          <p>{review.reason}</p>
          {error}
          <p>Edit cancels this draft and restores the form.</p>
          <div className="flex flex-wrap gap-2">
            {(["Approve", "Edit", "Cancel"] as const).map((a) => (
              <Button
                key={a}
                disabled={change.isPending}
                variant={a === "Approve" ? "primary" : "secondary"}
                onClick={() => transition(review, a)}
              >
                {a === "Approve" ? "Approve and submit" : a}
              </Button>
            ))}
          </div>
        </Modal>
      ) : (
        error
      )}
      <Results query={visits}>
        {(rows) =>
          rows.map((a) => (
            <Card key={a.id}>
              <Badge>{a.status}</Badge>
              <p>
                {a.department.name} · {a.preferred_date} · {a.time_window}
              </p>
              {a.status === "draft" && (
                <Button onClick={() => set(a)}>Review</Button>
              )}{" "}
              {a.status !== "cancelled" && (
                <Button
                  variant="danger"
                  disabled={change.isPending}
                  onClick={() => transition(a, "Cancel")}
                >
                  Cancel
                </Button>
              )}
            </Card>
          ))
        }
      </Results>
    </>
  );
}
