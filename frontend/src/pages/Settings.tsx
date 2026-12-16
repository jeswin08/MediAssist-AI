import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { api } from "../api";
import { useAuth } from "../features/auth/hooks";
import { Button, Modal, Card, Alert } from "../components/ui";
export default function Settings() {
  const { setSession } = useAuth(),
    go = useNavigate();
  const [open, set] = useState(false);
  const download = useMutation({
    mutationFn: api.exportData,
    onSuccess: (data) => {
      const link = document.createElement("a");
      link.href = URL.createObjectURL(
        new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
      );
      link.download = "mediassist.json";
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    },
  });
  const remove = useMutation({
    mutationFn: api.erase,
    onSuccess: () => {
      setSession();
      go("/", { replace: true });
    },
  });
  return (
    <Card>
      <h2 className="font-bold">Personal data</h2>
      <Button loading={download.isPending} onClick={() => download.mutate()}>
        Download JSON
      </Button>
      {download.error && <Alert type="error">{download.error.message}</Alert>}{" "}
      <Button variant="danger" onClick={() => set(true)}>
        Delete account
      </Button>
      {open && (
        <Modal
          title="Permanently delete your account?"
          close={() => set(false)}
        >
          <p>
            This removes your profile, report files, appointments and usage
            history. Shared knowledge and anonymized audit records remain.
          </p>
          {remove.error && <Alert type="error">{remove.error.message}</Alert>}
          <Button
            variant="danger"
            loading={remove.isPending}
            onClick={() => remove.mutate()}
          >
            Delete my data permanently
          </Button>{" "}
          <Button onClick={() => set(false)}>Cancel</Button>
        </Modal>
      )}
    </Card>
  );
}
