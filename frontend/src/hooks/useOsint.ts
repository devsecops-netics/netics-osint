import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, Platform } from "@/lib/api";

// --- mentions ---

export function useMentions(filters?: {
  platform?: string;
  sentiment?: string;
  since_hours?: number;
  page?: number;
}) {
  return useQuery({
    queryKey: ["mentions", filters],
    queryFn: () => api.mentions.list({ ...filters, page_size: 20 }),
    refetchInterval: 60_000, // refresca cada minuto
  });
}

export function useStats() {
  return useQuery({
    queryKey: ["stats"],
    queryFn: api.mentions.stats,
    refetchInterval: 60_000,
  });
}

export function useAnalyzeMention() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.mentions.analyze(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["mentions"] });
      qc.invalidateQueries({ queryKey: ["stats"] });
    },
  });
}

export function useNLQuery() {
  return useMutation({
    mutationFn: (query: string) => api.mentions.query(query),
  });
}

// --- keywords ---

export function useKeywords() {
  return useQuery({
    queryKey: ["keywords"],
    queryFn: api.keywords.list,
  });
}

export function useCreateKeyword() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ keyword, platforms }: { keyword: string; platforms: Platform[] }) =>
      api.keywords.create(keyword, platforms),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["keywords"] }),
  });
}

export function useDeleteKeyword() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.keywords.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["keywords"] }),
  });
}

export function useToggleKeyword() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.keywords.toggle(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["keywords"] }),
  });
}

// --- collector ---

export function useTriggerCollection() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: api.collector.triggerX,
    onSuccess: () => {
      // después de disparar, refrescamos menciones con un pequeño delay
      setTimeout(() => {
        qc.invalidateQueries({ queryKey: ["mentions"] });
        qc.invalidateQueries({ queryKey: ["stats"] });
      }, 3000);
    },
  });
}
