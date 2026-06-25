import { useState } from "react";
import { useMentions, useStats, useTriggerCollection } from "@/hooks/useOsint";
import { MentionCard } from "@/components/MentionCard";
import { KeywordsPanel } from "@/components/KeywordsPanel";
import { NLQueryBox } from "@/components/NLQueryBox";
import { SentimentChart } from "@/components/SentimentChart";
import { MetricCard, Spinner, EmptyState } from "@/components/ui";

type SentimentFilter = "" | "positive" | "negative" | "neutral";
type PlatformFilter = "" | "x" | "linkedin" | "facebook";

export function Dashboard() {
  const [sentiment, setSentiment] = useState<SentimentFilter>("");
  const [platform, setPlatform] = useState<PlatformFilter>("");
  const [page, setPage] = useState(1);

  const { data: stats } = useStats();
  const { data: mentions, isLoading, isFetching } = useMentions({
    sentiment: sentiment || undefined,
    platform: platform || undefined,
    page,
  });
  const trigger = useTriggerCollection();

  const totalPages = mentions ? Math.ceil(mentions.total / mentions.page_size) : 1;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* header */}
      <header className="bg-white border-b border-gray-100 px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-2 h-2 rounded-full bg-green-500" />
            <span className="text-sm font-medium text-gray-800">NETICS OSINT Monitor</span>
            <span className="text-xs text-gray-400">actualización cada 15 min</span>
          </div>
          <button
            onClick={() => trigger.mutate()}
            disabled={trigger.isPending}
            className="flex items-center gap-2 text-xs px-3 py-1.5 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
          >
            {trigger.isPending ? <Spinner size="sm" /> : (
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            )}
            Recolectar ahora
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-6 space-y-6">

        {/* métricas */}
        {stats && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <MetricCard
              label="menciones hoy"
              value={stats.total_mentions_today.toLocaleString()}
            />
            <MetricCard
              label="sentimiento negativo"
              value={`${stats.negative_pct}%`}
              highlight={stats.negative_pct > 20 ? "red" : "default"}
            />
            <MetricCard
              label="alertas activas"
              value={stats.active_alerts}
              highlight={stats.active_alerts > 0 ? "red" : "default"}
            />
            <MetricCard
              label="keywords activas"
              value={stats.active_keywords}
            />
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* feed principal */}
          <div className="lg:col-span-2 space-y-4">

            {/* filtros */}
            <div className="flex flex-wrap gap-2">
              {(["", "positive", "negative", "neutral"] as SentimentFilter[]).map((s) => (
                <button
                  key={s}
                  onClick={() => { setSentiment(s); setPage(1); }}
                  className={`text-xs px-3 py-1.5 rounded-lg border transition-colors ${
                    sentiment === s
                      ? "bg-gray-900 text-white border-gray-900"
                      : "border-gray-200 text-gray-500 hover:border-gray-300"
                  }`}
                >
                  {s === "" ? "todos" : s === "positive" ? "positivo" : s === "negative" ? "negativo" : "neutro"}
                </button>
              ))}
              <div className="h-5 w-px bg-gray-200 self-center" />
              {(["", "x", "linkedin", "facebook"] as PlatformFilter[]).map((p) => (
                <button
                  key={p}
                  onClick={() => { setPlatform(p); setPage(1); }}
                  className={`text-xs px-3 py-1.5 rounded-lg border transition-colors ${
                    platform === p
                      ? "bg-gray-900 text-white border-gray-900"
                      : "border-gray-200 text-gray-500 hover:border-gray-300"
                  }`}
                >
                  {p === "" ? "todas las redes" : p === "x" ? "X" : p === "linkedin" ? "LinkedIn" : "Facebook"}
                </button>
              ))}
              {isFetching && !isLoading && <Spinner size="sm" />}
            </div>

            {/* menciones */}
            {isLoading ? (
              <div className="flex justify-center py-12"><Spinner /></div>
            ) : mentions?.items.length === 0 ? (
              <EmptyState message="Sin menciones con estos filtros" />
            ) : (
              <div className="space-y-3">
                {mentions?.items.map((m) => (
                  <MentionCard key={m.id} mention={m} />
                ))}
              </div>
            )}

            {/* paginación */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between pt-2">
                <button
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page === 1}
                  className="text-xs px-3 py-1.5 border border-gray-200 rounded-lg disabled:opacity-30 hover:bg-gray-50 transition-colors"
                >
                  ← anterior
                </button>
                <span className="text-xs text-gray-400">
                  {page} / {totalPages} · {mentions?.total} menciones
                </span>
                <button
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  disabled={page === totalPages}
                  className="text-xs px-3 py-1.5 border border-gray-200 rounded-lg disabled:opacity-30 hover:bg-gray-50 transition-colors"
                >
                  siguiente →
                </button>
              </div>
            )}
          </div>

          {/* sidebar */}
          <div className="space-y-4">
            {stats && (
              <div className="bg-white border border-gray-100 rounded-xl p-5">
                <h2 className="text-sm font-medium text-gray-500 mb-3">Distribución sentimiento</h2>
                <SentimentChart stats={stats} />
              </div>
            )}
            <NLQueryBox />
            <KeywordsPanel />
          </div>
        </div>
      </main>
    </div>
  );
}
