import { Link } from "react-router-dom";
import { DisclaimerBanner } from "../components/layout";
import { useAuth } from "../features/auth/hooks";
export default function Home() {
  const { user } = useAuth();
  return (
    <section className="rounded-3xl bg-gradient-to-br from-slate-950 to-teal-800 text-white p-7 md:p-20 my-10 space-y-8">
      <p className="uppercase tracking-widest text-teal-200">
        Patient workspace
      </p>
      <h1 className="text-5xl md:text-7xl font-semibold tracking-tight max-w-3xl">
        Your care, organized in one place.
      </h1>
      <p className="max-w-lg text-xl">
        Ask informational questions, keep track of reports and prepare
        appointment requests for your review.
      </p>
      <div className="flex gap-6 items-center">
        {user ? (
          <Link to={user.role === "admin" ? "/admin" : "/app/chat"}>
            Open workspace →
          </Link>
        ) : (
          <>
            <Link
              className="rounded-xl bg-white p-3 text-teal-900 font-bold"
              to="/register"
            >
              Create account
            </Link>
            <Link to="/login">Sign in →</Link>
          </>
        )}
      </div>
      <DisclaimerBanner />
    </section>
  );
}
