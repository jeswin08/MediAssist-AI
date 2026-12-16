import { useQuery } from "@tanstack/react-query";
import { api } from "../../api";
export const useDepartments = (q = "") =>
  useQuery({
    queryKey: ["departments", q],
    queryFn: () => api.searchDepartments(q),
  });
