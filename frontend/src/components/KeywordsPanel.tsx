import { useState } from "react";
import { Platform } from "@/lib/api";
import { useKeywords, useCreateKeyword, useDeleteKeyword, useToggleKeyword } from "@/hooks/useOsint";
import { Spinner } from "@/components/ui";

const ALL_PLATFORMS: Platform[] = ["x", "linkedin", "facebook"];
const platformLabel: Record<Platform, string> = { x: "X", linkedin: "LinkedIn", facebook: "Facebook" };

export function KeywordsPanel() {
  const { data: keywords, isLoading } = useKeywords();
  const create = useCreateKeyword();
  const remove = useDeleteKeyword();
  const toggle = useToggleKeyword();

  const [keyword, setKeyword] = useState("");
  const [platforms, setPlatforms] = useState<Platform[]>(["x", "linkedin", "facebook"]);
  const [error, setError] = useState("");

  function togglePlatform(p: Platform) {
    setPlatforms((prev) =>
      prev.includes(p) ? prev.filter((x) => x !== p) : [...prev, p]
    );
  }

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (!keyword.trim()) return;
    if (platforms.length === 0) {
      setError("Selecciona al menos una plataforma.");
      return;
    }
    try {
      await create.mutateAsync({ keyword: keyword.trim(), platforms });
      setKeyword("");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Error al crear keyword");
    }
  }

  return (
    <div className="bg-white border border-gray-100 rounded-xl p-5">
      <h2 className="text-sm font-medium text-gray-500 mb-4">Keywords monitoreadas</h2>

      {/* form */}
      <form onSubmit={handleAdd} className="mb-4 space-y-3">
        <input
          type="text"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          placeholder="Nuevo término..."
          className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-1 focus:ring-blue-400"
        />
        <div className="flex gap-2">
          {ALL_PLATFORMS.map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => togglePlatform(p)}
              className={`text-xs px-2.5 py-1 rounded border transition-colors ${
                platforms.includes(p)
                  ? "bg-blue-50 border-blue-300 text-blue-700"
                  : "border-gray-200 text-gray-400 hover:border-gray-300"
              }`}
            >
              {platformLabel[p]}
            </button>
          ))}
        </div>
        {error && <p className="text-xs text-red-500">{error}</p>}
        <button
          type="submit"
          disabled={create.isPending || !keyword.trim()}
          className="w-full text-sm bg-gray-900 text-white rounded-lg py-2 hover:bg-gray-700 transition-colors disabled:opacity-40 flex items-center justify-center gap-2"
        >
          {create.isPending && <Spinner size="sm" />}
          Agregar keyword
        </button>
      </form>

      {/* list */}
      {isLoading ? (
        <div className="flex justify-center py-4"><Spinner /></div>
      ) : (
        <ul className="space-y-2">
          {keywords?.map((kw) => (
            <li
              key={kw.id}
              className={`flex items-center gap-2 px-3 py-2 rounded-lg border text-sm transition-opacity ${
                kw.active ? "border-gray-100 bg-gray-50" : "border-gray-100 opacity-50"
              }`}
            >
              <span className="flex-1 font-medium text-gray-800">{kw.keyword}</span>
              <span className="text-xs text-gray-400">
                {kw.platforms.map((p) => platformLabel[p]).join(" · ")}
              </span>
              <button
                onClick={() => toggle.mutate(kw.id)}
                title={kw.active ? "Desactivar" : "Activar"}
                className="text-gray-300 hover:text-blue-500 transition-colors"
              >
                <svg className="w-4 h-4" fill={kw.active ? "currentColor" : "none"} viewBox="0 0 24 24" stroke="currentColor">
                  <circle cx="12" cy="12" r="5" strokeWidth={2} />
                </svg>
              </button>
              <button
                onClick={() => remove.mutate(kw.id)}
                title="Eliminar"
                className="text-gray-300 hover:text-red-400 transition-colors"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </li>
          ))}
          {keywords?.length === 0 && (
            <p className="text-xs text-gray-400 text-center py-3">
              Sin keywords — agrega una para empezar a monitorear.
            </p>
          )}
        </ul>
      )}
    </div>
  );
}
