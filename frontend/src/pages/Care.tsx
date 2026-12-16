import { useState } from "react";
import { Link } from "react-router-dom";
import { useDepartments } from "../features/navigation/hooks";
import { Input, Card, Results } from "../components/ui";
export default function Care() {
  const [q, set] = useState("");
  const query = useDepartments(q);
  return (
    <>
      <Input
        aria-label="Search departments"
        placeholder="Search by department or keyword"
        onChange={(e) => set(e.target.value)}
      />
      <Results query={query}>
        {(rows) => (
          <div className="grid lg:grid-cols-2 gap-4">
            {rows.map((d) => (
              <Card key={d.id}>
                <h2 className="font-bold text-xl">{d.name}</h2>
                <p>{d.description}</p>
                <small>{d.reason}</small>
                <a
                  className="underline"
                  href={d.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {d.source_title}
                </a>
                <Link
                  className="block text-teal-800 font-bold"
                  to={"/app/appointments?department=" + d.id}
                >
                  Prepare appointment →
                </Link>
              </Card>
            ))}
          </div>
        )}
      </Results>
    </>
  );
}
