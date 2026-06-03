import { useCallback, useState } from "react";

type UploadState =
  | { status: "idle" }
  | { status: "uploading" }
  | { status: "done"; total: number; newChunks: number; skipped: number }
  | { status: "error"; message: string };

export default function FileUpload() {
  const [state, setState] = useState<UploadState>({ status: "idle" });
  const [dragging, setDragging] = useState(false);

  const upload = useCallback(async (file: File) => {
    setState({ status: "uploading" });
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch(`${import.meta.env.VITE_API_URL}/ingest`, {
        method: "POST",
        body: form,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        setState({ status: "error", message: err.detail ?? "Upload failed" });
        return;
      }
      const data = await res.json();
      setState({ status: "done", total: data.total, newChunks: data.new, skipped: data.skipped });
    } catch (e) {
      setState({ status: "error", message: (e as Error).message });
    }
  }, []);

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) upload(file);
    },
    [upload]
  );

  return (
    <div className="flex flex-col gap-4 p-6 bg-gray-900 rounded-xl border border-gray-700 h-full">
      <h2 className="text-lg font-semibold text-gray-100">Upload Social Export</h2>
      <p className="text-sm text-gray-400">
        Accepts <span className="font-mono text-gray-300">.csv</span> (LinkedIn) or{" "}
        <span className="font-mono text-gray-300">.json</span> (Twitter / Instagram)
      </p>

      <label
        className={`flex-1 flex flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed cursor-pointer transition-colors min-h-[160px]
          ${dragging ? "border-violet-400 bg-violet-950/30" : "border-gray-600 hover:border-gray-400"}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <svg className="w-10 h-10 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
            d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
        </svg>
        <span className="text-sm text-gray-400">Drag & drop or click to browse</span>
        <input
          type="file"
          accept=".csv,.json"
          className="hidden"
          onChange={(e) => { const f = e.target.files?.[0]; if (f) upload(f); }}
        />
      </label>

      {state.status === "uploading" && (
        <div className="flex items-center gap-2 text-sm text-violet-300">
          <span className="animate-spin">⏳</span> Ingesting…
        </div>
      )}
      {state.status === "done" && (
        <div className="rounded-lg bg-green-950/50 border border-green-700 px-4 py-3 text-sm">
          <p className="text-green-300 font-medium">Ingested successfully</p>
          <p className="text-gray-400 mt-1">
            {state.total} chunks total · <span className="text-green-400">{state.newChunks} new</span> ·{" "}
            <span className="text-gray-500">{state.skipped} skipped (dedup)</span>
          </p>
        </div>
      )}
      {state.status === "error" && (
        <div className="rounded-lg bg-red-950/50 border border-red-700 px-4 py-3 text-sm text-red-300">
          {state.message}
        </div>
      )}
    </div>
  );
}
