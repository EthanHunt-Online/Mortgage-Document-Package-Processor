import Link from "next/link";

import { getPackages } from "../components/api";

export default async function DashboardPage() {
  const packages = await getPackages();
  const openReviews = packages.filter((item) => item.status === "needs_review").length;
  const completed = packages.filter((item) => item.status === "completed").length;

  return (
    <main>
      <h1>Mortgage package dashboard</h1>
      <p className="muted">Poll FastAPI for package status, exceptions, and reviewer work queues.</p>
      <section className="grid">
        <div className="card"><h2>{packages.length}</h2><p>Total packages</p></div>
        <div className="card"><h2>{openReviews}</h2><p>Need human review</p></div>
        <div className="card"><h2>{completed}</h2><p>Completed</p></div>
      </section>
      <section className="card" style={{ marginTop: 24 }}>
        <h2>Recent packages</h2>
        <table>
          <thead><tr><th>File</th><th>Status</th><th>Pages</th><th>Updated</th><th /></tr></thead>
          <tbody>
            {packages.map((item) => (
              <tr key={item.id}>
                <td>{item.file_name}</td>
                <td><span className={`status ${item.status}`}>{item.status.replace("_", " ")}</span></td>
                <td>{item.page_count}</td>
                <td>{new Date(item.updated_at).toLocaleString()}</td>
                <td><Link className="button" href={`/packages/${item.id}`}>Review</Link></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
