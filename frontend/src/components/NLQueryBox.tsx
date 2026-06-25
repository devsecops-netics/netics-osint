import { useState } from "react";
import { useNLQuery } from "@/hooks/useOsint";
import { Spinner } from "@/components/ui";

const SUGGESTIONS = [
  "¿Cuál es el sentimiento general esta semana?",
  "¿Hay algún riesgo reputacional activo?",
  "¿Qué oportunidades comerciales aparecieron?",
  "¿Qué temas dominan las menciones negativas?",
];

export function NLQueryBox() {
  const [input, setInput] = useState("");
  const query = useNLQuery();

  function submit(text: string) {
    if (!text.trim()) return;
    query.mutate(text.trim());
    setInput(text.trim());
  }

  return (
    <div className="bg-white border border-gray-100 rounded-xl p-5">
      <h2 className="text-sm font-medium text-gray-500 mb-3">Consulta en lenguaje natural</h2>

      <div className="flex gap-2 mb-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit(input)}
          placeholder="Pregunta sobre las menciones..."
          className="flex-1 text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-1 focus:ring-blue-400"
        />
        <button
          onClick={() => submit(input)}
          disabled={query.isPending || !input.trim()}
          className="px-4 py-2 bg-gray-900 text-white text-sm rounded-lg hover:bg-gray-700 transition-colors disabled:opacity-40 flex items-center gap-2"
        >
          {query.isPending ? <Spinner size="sm" /> : "Preguntar"}
        </button>
      </div>

      {/* sugerencias */}
      {!query.data && (
        <div className="flex flex-wrap gap-2 mb-3">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              onClick={() => submit(s)}
              className="text-xs text-gray-500 border border-gray-200 rounded-full px-3 py-1 hover:border-blue-300 hover:text-blue-600 transition-colors"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* respuesta */}
      {query.data && (
        <div className="mt-3 bg-blue-50 rounded-lg p-4">
          <p className="text-xs text-blue-500 mb-1 font-medium">{query.data.query}</p>
          <p className="text-sm text-gray-800 leading-relaxed">{query.data.answer}</p>
        </div>
      )}

      {query.isError && (
        <p className="text-xs text-red-500 mt-2">
          {query.error instanceof Error ? query.error.message : "Error al consultar"}
        </p>
      )}
    </div>
  );
}
