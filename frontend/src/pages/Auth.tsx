import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../features/auth/hooks";
import { Input, Card, Button, Alert } from "../components/ui";
export default function Auth() {
  const l = useLocation(),
    go = useNavigate(),
    { setSession } = useAuth(),
    signup = l.pathname === "/register";
  const schema = z
    .object({
      email: z.email(),
      password: z.string().min(8),
      name: signup ? z.string().trim().min(1) : z.string().optional(),
      confirm: z.string().optional(),
    })
    .refine((d) => !signup || d.password === d.confirm, {
      path: ["confirm"],
      message: "Passwords must match",
    });
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(schema) });
  return (
    <div className="max-w-md mx-auto">
      <Card>
        <form
          noValidate
          className="space-y-4"
          onSubmit={handleSubmit(async ({ email, password, name }) => {
            try {
              const a = signup
                ? await api.register({ email, password, name: name! })
                : await api.login({ email, password });
              setSession(a);
              go(
                l.state?.from ??
                  (a.user.role === "admin" ? "/admin" : "/app/chat"),
                { replace: true },
              );
            } catch (e) {
              setError("root", { message: (e as Error).message });
            }
          })}
        >
          {(["name", "email", "password", "confirm"] as const).map((k) =>
            !signup && (k === "name" || k === "confirm") ? null : (
              <div key={k}>
                <label>
                  {
                    {
                      name: "Name",
                      email: "Email",
                      password: "Password",
                      confirm: "Confirm password",
                    }[k]
                  }
                  <Input
                    type={
                      k === "name" ? "text" : k === "email" ? k : "password"
                    }
                    {...register(k)}
                  />
                </label>
                {errors[k] && <Alert type="error">{errors[k].message}</Alert>}
              </div>
            ),
          )}
          {errors.root && <Alert type="error">{errors.root.message}</Alert>}
          <Button loading={isSubmitting}>
            {signup ? "Register" : "Sign in"}
          </Button>
        </form>
        <Link to={signup ? "/login" : "/register"}>
          {signup ? "Sign in" : "Create account"}
        </Link>
      </Card>
    </div>
  );
}
