import { getPackage } from "../../../components/api";

export default async function PackageDetailPage({ params }: { params: { id: string } }) {
  const item = await getPackage(params.id);
  return (
    <main>
      <a href="/">← Back</a>
      <h1>{item.file_name}</h1>
      <p><span className={`status ${item.status}`}>{item.status.replace("_", " ")}</span> · {item.page_count} pages</p>
      <section className="grid">
        <div className="card">
          <h2>Exceptions</h2>
          {item.exceptions.length === 0 ? <p className="muted">No exceptions.</p> : item.exceptions.map((exception) => (
            <article key={exception.id}>
              <strong>{exception.reason_code}</strong>
              <p>{exception.message}</p>
              <p className="muted">{exception.stage} · {exception.status}</p>
            </article>
          ))}
        </div>
        <div className="card">
          <h2>Documents</h2>
          {item.documents.map((document) => (
            <article key={document.id}>
              <strong>{document.label}</strong>
              <p className="muted">Pages {document.page_ids.join(", ")}</p>
              <pre>{JSON.stringify(document.extracted_json, null, 2)}</pre>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
