import { createContext, useContext } from "react";
import type { User, AuthResponse } from "../../types";
export const Context = createContext<{
  user?: User;
  setSession: (a?: AuthResponse) => void;
}>({ setSession: () => {} });
export const useAuth = () => useContext(Context);
