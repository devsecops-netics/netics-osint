const BASE = "/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  return res.json();
}

// --- types ---

export type Platform = "x" | "linkedin" | "facebook";
export type Sentiment = "positive" | "negative" | "neutral";
export type Intent = "lead" | "risk" | "neutral" | "complaint" | "praise";

export interface Mention {
  id: string;
  external_id: string;
  platform: Platform;
  text: string;
  author_handle: string;
  author_name: string;
  author_followers: number;
  url: string;
  published_at: string;
  collected_at: string;
  sentiment: Sentiment | null;
  intent: Intent | null;
  ai_summary: string | null;
  ai_action: string | null;
  keywords_matched: string[];
  impressions: number | null;
  engagement: number | null;
  processed: boolean;
}

export interface MentionListResponse {
  total: number;
  page: number;
  page_size: number;
  items: Mention[];
}

export interface Stats {
  total_mentions_today: number;
  negative_pct: number;
  active_alerts: number;
  active_keywords: number;
  by_platform: Record<string, number>;
  by_sentiment: Record<string, number>;
}

export interface Keyword {
  id: string;
  keyword: string;
  active: boolean;
  platforms: Platform[];
  created_at: string;
}

export interface NLQueryResponse {
  query: string;
  answer: string;
  mentions_referenced: string[];
}

// --- mentions ---

export const api = {
  mentions: {
    list: (params?: {
      platform?: string;
      sentiment?: string;
      since_hours?: number;
      page?: number;
      page_size?: number;
    }) => {
      const q = new URLSearchParams();
      if (params?.platform) q.set("platform", params.platform);
      if (params?.sentiment) q.set("sentiment", params.sentiment);
      if (params?.since_hours) q.set("since_hours", String(params.since_hours));
      if (params?.page) q.set("page", String(params.page));
      if (params?.page_size) q.set("page_size", String(params.page_size));
      return request<MentionListResponse>(`/mentions?${q}`);
    },

    get: (id: string) => request<Mention>(`/mentions/${id}`),

    analyze: (id: string) =>
      request<Mention>(`/mentions/${id}/analyze`, { method: "POST" }),

    query: (query: string) =>
      request<NLQueryResponse>("/mentions/query", {
        method: "POST",
        body: JSON.stringify({ query }),
      }),

    stats: () => request<Stats>("/mentions/stats"),
  },

  keywords: {
    list: () => request<Keyword[]>("/keywords"),

    create: (keyword: string, platforms: Platform[]) =>
      request<Keyword>("/keywords", {
        method: "POST",
        body: JSON.stringify({ keyword, platforms }),
      }),

    delete: (id: string) =>
      request<void>(`/keywords/${id}`, { method: "DELETE" }),

    toggle: (id: string) =>
      request<Keyword>(`/keywords/${id}/toggle`, { method: "PATCH" }),
  },

  collector: {
    triggerX: () =>
      request<{ task_id: string; status: string }>("/collector/x/trigger", {
        method: "POST",
      }),

    taskStatus: (taskId: string) =>
      request<{ task_id: string; status: string; result: unknown }>(
        `/collector/x/task/${taskId}`
      ),
  },
};
