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
  useQuery({ queryKey: ["sources"], queryFn: api.listSources });
export function useSave() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async (d: Source | string) => {
      if (typeof d === "string") await api.deleteSource(d);
      else await api.addSource(d);
    },
    onSuccess: () => client.invalidateQueries({ queryKey: ["sources"] }),
  });
}
