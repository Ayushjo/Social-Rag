import { useState } from "react";

export interface Source {
  index: number;
  platform: string;
  date: string;
  url?: string;
  snippet: string;
}

interface Props {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  streaming?: boolean;
}

const PLATFORM_COLORS: Record<string, string> = {
  linkedin: "bg-blue-800 text-blue-200",
  twitter: "bg-sky-800 text-sky-200",
  instagram: "bg-pink-800 text-pink-200",
};

export default function Message({ role, content, sources, streaming }: Props) {
  const [showSources, setShowSources] = useState(false);

  return (
    <div className={`flex gap-3 ${role === "user" ? "flex-row-reverse" : "flex-row"}`}>
      <div className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center text-xs font-bold
        ${role === "user" ? "bg-violet-600 text-white" : "bg-gray-700 text-gray-300"}`}>
        {role === "user" ? "U" : "AI"}
      </div>

      <div className={`max-w-[80%] ${role === "user" ? "items-end" : "items-start"} flex flex-col gap-2`}>
        <div className={`rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap
          ${role === "user"
            ? "bg-violet-700 text-white rounded-tr-sm"
            : "bg-gray-800 text-gray-100 rounded-tl-sm"
          }`}>
          {content}
          {streaming && <span className="inline-block w-2 h-4 bg-gray-400 ml-1 animate-pulse rounded-sm" />}
        </div>

        {sources && sources.length > 0 && (
          <div className="w-full">
            <button
              onClick={() => setShowSources((s) => !s)}
              className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
            >
              {showSources ? "▾" : "▸"} {sources.length} source{sources.length > 1 ? "s" : ""}
            </button>
            {showSources && (
              <div className="mt-2 flex flex-col gap-2">
                {sources.map((src) => (
                  <div key={src.index} className="rounded-lg bg-gray-900 border border-gray-700 px-3 py-2 text-xs">
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`rounded px-1.5 py-0.5 font-medium text-[11px] ${PLATFORM_COLORS[src.platform] ?? "bg-gray-700 text-gray-300"}`}>
                        [{src.index}] {src.platform}
                      </span>
                      <span className="text-gray-500">{src.date}</span>
                      {src.url && (
                        <a href={src.url} target="_blank" rel="noreferrer" className="text-violet-400 hover:underline ml-auto">
                          link ↗
                        </a>
                      )}
                    </div>
                    <p className="text-gray-400 line-clamp-2">{src.snippet}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
