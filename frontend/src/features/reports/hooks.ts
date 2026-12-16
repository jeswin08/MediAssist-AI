import { useMutation } from "@tanstack/react-query";
import { api } from "../../api";
export const useSubmit = () => useMutation({ mutationFn: api.uploadReport });
import { useQuery } from "@tanstack/react-query";
export const useReports = () =>
  useQuery({
    queryKey: ["reports"],
    queryFn: api.getReports,
    refetchInterval: (q) =>
      q.state.data?.some((r) => r.status === "uploaded") ? 2500 : false,
  });
