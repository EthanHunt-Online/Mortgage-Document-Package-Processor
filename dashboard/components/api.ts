export type PackageSummary = {
  id: string;
  file_name: string;
  status: "received" | "processing" | "needs_review" | "completed" | "failed";
  page_count: number;
  created_at: string;
  updated_at: string;
};

export type ProcessingException = {
  id: string;
  stage: string;
  reason_code: string;
  message: string;
  status: "open" | "resolved";
};

export type PackageDetail = PackageSummary & {
  exceptions: ProcessingException[];
  documents: Array<{ id: string; label: string; page_ids: string[]; extracted_json: Record<string, unknown> }>;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api";

export async function getPackages(): Promise<PackageSummary[]> {
  const response = await fetch(`${API_BASE}/packages`, { cache: "no-store" });
  if (!response.ok) throw new Error("Failed to load packages");
  return response.json();
}

export async function getPackage(id: string): Promise<PackageDetail> {
  const response = await fetch(`${API_BASE}/packages/${id}`, { cache: "no-store" });
  if (!response.ok) throw new Error("Failed to load package");
  return response.json();
}
