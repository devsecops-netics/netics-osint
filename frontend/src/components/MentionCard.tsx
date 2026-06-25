import { formatDistanceToNow } from "date-fns";
import { es } from "date-fns/locale";
import { Mention } from "@/lib/api";
import { PlatformBadge, SentimentBadge, IntentBadge, Spinner } from "@/components/ui";
import { useAnalyzeMention } from "@/hooks/useOsint";

interface MentionCardProps {
  mention: Mention;
}

export function MentionCard({ mention }: MentionCardProps) {
  const analyze = useAnalyzeMention();

  const timeAgo = formatDistanceToNow(new Date(mention.collected_at), {
    addSuffix: true,
    locale: es,
  });

  return (
    <div className="border border-gray-100 rounded-lg p-4 hover:border-gray-200 transition-colors">
      <div className="flex items-center gap-2 mb-2 flex-wrap">
        <PlatformBadge value={mention.platform} />
        {mention.sentiment && <SentimentBadge value={mention.sentiment} />}
        {mention.intent && mention.intent !== "neutral" && (
          <IntentBadge value={mention.intent} />
        )}
        {!mention.processed && (
          <button
            onClick={() => analyze.mutate(mention.id)}
            disabled={analyze.isPending}
            className="ml-auto flex items-center gap-1.5 text-xs text-gray-400 hover:text-blue-600 transition-colors disabled:opacity-50"
          >
            {analyze.isPending ? (
              <Spinner size="sm" />
            ) : (
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            )}
            analizar
          </button>
        )}
      </div>

      <p className="text-sm text-gray-800 leading-relaxed mb-2">{mention.text}</p>

      {mention.ai_summary && (
        <div className="bg-blue-50 rounded px-3 py-2 mb-2">
          <p className="text-xs text-blue-700">{mention.ai_summary}</p>
          {mention.ai_action && (
            <p className="text-xs text-blue-900 font-medium mt-1">
              → {mention.ai_action}
            </p>
          )}
        </div>
      )}

      <div className="flex items-center gap-3 text-xs text-gray-400">
        <a
          href={mention.url}
          target="_blank"
          rel="noopener noreferrer"
          className="hover:text-blue-500 transition-colors font-medium"
        >
          {mention.author_handle}
        </a>
        <span>{mention.author_followers.toLocaleString()} seguidores</span>
        {mention.impressions != null && (
          <span>{mention.impressions.toLocaleString()} imp.</span>
        )}
        <span className="ml-auto">{timeAgo}</span>
      </div>
    </div>
  );
}
