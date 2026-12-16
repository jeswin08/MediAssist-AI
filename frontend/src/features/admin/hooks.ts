import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../api";
import type { Source } from "../../types";
export const useStats = () =>
  useQuery({ queryKey: ["stats"], queryFn: api.getUsage });
export const useLog = (page: number, c: string) =>
  useQuery({
    queryKey: ["log", page, c],
    queryFn: () => api.getUsageLog(page, c),
  });
export const useSources = () =>
  useQuery({
    queryKey: ["sources"],
    queryFn: api.listSources,
    refetchInterval: (q) =>
      q.state.data?.some((s) => s.status === "pending") ? 2500 : false,
  });
export function useSave() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async (d: Source | string | { reindex: string }) => {
      if (typeof d === "string") await api.deleteSource(d);
      else if ("reindex" in d) await api.reindex(d.reindex);
      else await api.addSource(d);
    },
    onSuccess: () =>
      Promise.all(
        ["sources", "audit"].map((key) =>
          client.invalidateQueries({ queryKey: [key] }),
        ),
      ),
  });
}
