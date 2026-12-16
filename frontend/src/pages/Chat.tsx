import { Dictate, ReadAloud } from "../features/chat/Voice";
import { useEffect, useState, useRef } from "react";
import { useSubmit } from "../features/chat/hooks";
import { Link } from "react-router-dom";
import { Card, Button, Alert, Textarea } from "../components/ui";
import type { ChatMessage } from "../types";
export default function Chat() {
  const [history, set] = useState<ChatMessage[]>([]),
    [value, write] = useState(""),
    send = useSubmit(history),
    end = useRef<HTMLDivElement>(null);
  useEffect(() => end.current?.scrollIntoView?.(), [history, send.status]);
  function submit(message: string) {
    if (!message.trim() || send.isPending) return;
    write("");
    send.mutate(message, {
      onSuccess: (reply) => set((h) => [...h, { message, reply }]),
    });
  }
  return (
    <Card>
      <div
        aria-live="polite"
        className="space-y-4 h-[50vh] overflow-auto break-words"
      >
        {!history.length && !send.variables && (
          <div className="space-y-4 py-10">
            <h2 className="text-xl font-bold">What would you like to know?</h2>
            {[
              "What does hemoglobin measure?",
              "Prepare an ENT appointment",
            ].map((q) => (
              <div key={q}>
                <Button variant="secondary" onClick={() => submit(q)}>
                  {q}
                </Button>
              </div>
            ))}
          </div>
        )}
        {[
          ...history,
          ...(send.isPending || send.isError
            ? [{ message: send.variables, reply: undefined }]
            : []),
        ].map(({ message, reply }, i) => (
          <div key={i} className="space-y-3">
            <p className="ml-auto max-w-[85%] w-fit bg-teal-800 text-white p-3 rounded-xl">
              {message}
            </p>
            {reply && (
              <>
                <Alert
                  type={reply.confidence === "grounded" ? "info" : "warning"}
                >
                  {reply.confidence === "insufficient_sources" && (
                    <strong>Insufficient sources · </strong>
                  )}
                  {reply.answer}
                </Alert>
                <ReadAloud text={reply.answer} />{" "}
                {reply.citations.map((c) => (
                  <details key={c.url}>
                    <summary className="cursor-pointer bg-blue-100 rounded-full w-fit px-3">
                      {c.title}
                    </summary>
                    {c.snippet}{" "}
                    <a
                      href={/^https?:\/\//i.test(c.url) ? c.url : undefined}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="underline"
                    >
                      {c.publisher}
                    </a>
                  </details>
                ))}
                {reply.proposed_action && (
                  <Card>
                    <h3>{reply.proposed_action.department} · Proposed visit</h3>
                    <Link
                      className="text-teal-800 underline"
                      to={
                        "/app/appointments?department=" +
                        reply.proposed_action.department_id
                      }
                      state={{ reason: reply.proposed_action.reason }}
                    >
                      Review and create draft
                    </Link>
                  </Card>
                )}
                <small>
                  {reply.route} · {reply.disclaimer}
                </small>
              </>
            )}
          </div>
        ))}
        {send.isPending && "Typing…"}
        {send.isError && (
          <Alert type="error">
            {send.error.message}
            <Button onClick={() => submit(send.variables)}>Retry</Button>
          </Alert>
        )}
        <div ref={end} />
      </div>
      <div className="flex items-center gap-2">
        <Textarea
          aria-label="Question"
          placeholder="Ask a question…"
          value={value}
          onChange={(e) => write(e.target.value)}
          onKeyDown={(e) => {
            if (
              e.key === "Enter" &&
              !e.shiftKey &&
              !e.nativeEvent.isComposing
            ) {
              e.preventDefault();
              submit(value);
            }
          }}
        />
        <Button loading={send.isPending} onClick={() => submit(value)}>
          Send
        </Button>
      </div>
      <Dictate write={write} />
    </Card>
  );
}
