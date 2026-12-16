import { Context, useAuth } from "./hooks";
import { useState, type ReactNode } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { api, remember, token } from "../../api";
import type { User, AuthResponse } from "../../types";
import { Skeleton } from "../../components/ui";
export function AuthProvider({ children }: { children: ReactNode }) {
  const client = useQueryClient();
  const [signed, set] = useState(!!token);
  const me = useQuery({
    queryKey: ["me"],
    queryFn: api.me,
    enabled: signed,
    retry: false,
    staleTime: Infinity,
  });
  function setSession(a?: AuthResponse) {
    client.clear();
    remember(a?.access_token ?? null);
    if (a) client.setQueryData(["me"], a.user);
    set(!!a);
  }
  return (
    <Context.Provider
      value={{ user: signed ? me.data : undefined, setSession }}
    >
      {signed && me.isPending ? <Skeleton /> : children}
    </Context.Provider>
  );
}
export function ProtectedRoute({ role }: { role?: User["role"] }) {
  const { user } = useAuth();
  const l = useLocation();
  return !user ? (
    <Navigate replace to="/login" state={{ from: l.pathname + l.search }} />
  ) : role && role !== user.role ? (
    <Navigate replace to="/forbidden" />
  ) : (
    <Outlet />
  );
}
