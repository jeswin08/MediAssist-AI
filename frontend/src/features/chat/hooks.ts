import { useMutation } from "@tanstack/react-query";
import { api } from "../../api";
import type { ChatMessage, Turn } from "../../types";
export function useSubmit(history: ChatMessage[]) {
  return useMutation({
    mutationFn: (message: string) =>
      api.sendMessage(
        message,
        history.slice(-3).flatMap<Turn>((t) => [
          { role: "user", content: t.message },
          { role: "assistant", content: t.reply?.answer ?? "" },
        ]),
      ),
  });
}
