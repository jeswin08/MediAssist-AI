import { useMutation } from "@tanstack/react-query";
import { api } from "../../api";
export const useSubmit = () => useMutation({ mutationFn: api.sendMessage });
