import { useState } from "react";
import { useLog } from "../features/admin/hooks";
import { Results, Table, Button, Select, Card } from "../components/ui";
export default function Usage() {
  const [page, set] = useState(1),
    [c, filter] = useState(""),
    query = useLog(page, c);
  return (
    <Card>
      <Select
        aria-label="Confidence"
        onChange={(e) => {
          set(1);
          filter(e.target.value);
        }}
      >
        <option value="">All confidence levels</option>
        <option>grounded</option>
        <option>insufficient_sources</option>
      </Select>
      <Results query={query}>
        {(rows) => (
          <Table
            headers={["Date", "Question", "Confidence", "Latency", "Flagged"]}
          >
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{new Date(r.created_at).toLocaleString()}</td>
                <td>{r.query_text}</td>
                <td>{r.confidence}</td>
                <td>{r.response_ms} ms</td>
                <td>{String(r.flagged)}</td>
              </tr>
            ))}
          </Table>
        )}
      </Results>
      <Button disabled={page === 1} onClick={() => set(page - 1)}>
        Previous
      </Button>{" "}
      {page}{" "}
      <Button
        disabled={query.data?.length !== 10}
        onClick={() => set(page + 1)}
      >
        Next
      </Button>
    </Card>
  );
}
