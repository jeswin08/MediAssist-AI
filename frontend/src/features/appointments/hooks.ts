import { useMutation } from "@tanstack/react-query";
import { api } from "../../api";
export const useSubmit = () =>
  useMutation({ mutationFn: api.createAppointmentDraft });
import { useQuery } from "@tanstack/react-query";
export const useVisits = () =>
  useQuery({ queryKey: ["visits"], queryFn: api.listAppointments });
export const useTransition = () =>
  useMutation({
    mutationFn: ({ id, approve }: { id: string; approve: boolean }) =>
      approve ? api.approveAppointment(id) : api.cancelAppointment(id),
  });
