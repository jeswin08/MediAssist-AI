import { createContext, useContext } from "react";
export const Toast = createContext<(message: string) => void>(() => {});
export const useToast = () => useContext(Toast);
