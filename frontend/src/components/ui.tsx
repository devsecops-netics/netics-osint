import { clsx } from "clsx";
import { Sentiment, Platform, Intent } from "@/lib/api";

// --- Badge ---

const sentimentStyles: Record<Sentiment, string> = {
  positive: "bg-green-50 text-green-800 border-green-200",
  negative: "bg-red-50 text-red-800 border-red-200",
  neutral: "bg-gray-100 text-gray-600 border-gray-200",
};

const sentimentLabel: Record<Sentiment, string> = {
  positive: "positivo",
  negative: "negativo",
  neutral: "neutro",
};

const platformStyles: Record<Platform, string> = {
  x: "bg-blue-50 text-blue-800 border-blue-200",
  linkedin: "bg-indigo-50 text-indigo-800 border-indigo-200",
  facebook: "bg-teal-50 text-teal-800 border-teal-200",
};

const platformLabel: Record<Platform, string> = {
  x: "X",
  linkedin: "LinkedIn",
  facebook: "Facebook",
};

const intentLabel: Record<Intent, string> = {
  lead: "lead",
  risk: "riesgo",
  neutral: "neutro",
  complaint: "queja",
  praise: "elogio",
};

const intentStyles: Record<Intent, string> = {
  lead: "bg-teal-50 text-teal-800 border-teal-200",
  risk: "bg-red-50 text-red-800 border-red-200",
  neutral: "bg-gray-100 text-gray-600 border-gray-200",
  complaint: "bg-orange-50 text-orange-800 border-orange-200",
  praise: "bg-green-50 text-green-800 border-green-200",
};

interface BadgeProps {
  children: React.ReactNode;
  className?: string;
}

export function Badge({ children, className }: BadgeProps) {
  return (
    <span
      className={clsx(
        "inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border",
        className
      )}
    >
      {children}
    </span>
  );
}

export function SentimentBadge({ value }: { value: Sentiment | null }) {
  if (!value) return null;
  return (
    <Badge className={sentimentStyles[value]}>{sentimentLabel[value]}</Badge>
  );
}

export function PlatformBadge({ value }: { value: Platform }) {
  return (
    <Badge className={platformStyles[value]}>{platformLabel[value]}</Badge>
  );
}

export function IntentBadge({ value }: { value: Intent | null }) {
  if (!value) return null;
  return <Badge className={intentStyles[value]}>{intentLabel[value]}</Badge>;
}

// --- MetricCard ---

interface MetricCardProps {
  label: string;
  value: string | number;
  sub?: string;
  highlight?: "red" | "green" | "default";
}

export function MetricCard({ label, value, sub, highlight = "default" }: MetricCardProps) {
  const valueColor = {
    red: "text-red-700",
    green: "text-green-700",
    default: "text-gray-900",
  }[highlight];

  return (
    <div className="bg-gray-50 rounded-lg p-4 border border-gray-100">
      <p className="text-xs text-gray-500 mb-1">{label}</p>
      <p className={clsx("text-2xl font-medium", valueColor)}>{value}</p>
      {sub && <p className="text-xs text-gray-400 mt-1">{sub}</p>}
    </div>
  );
}

// --- Spinner ---

export function Spinner({ size = "md" }: { size?: "sm" | "md" }) {
  return (
    <div
      className={clsx(
        "border-2 border-gray-200 border-t-blue-500 rounded-full animate-spin",
        size === "sm" ? "w-4 h-4" : "w-6 h-6"
      )}
    />
  );
}

// --- EmptyState ---

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-gray-400">
      <svg className="w-10 h-10 mb-3 opacity-40" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
          d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
      </svg>
      <p className="text-sm">{message}</p>
    </div>
  );
}
