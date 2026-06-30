import { apiClient } from "@/services/apiClient";
import type { CachedStat, Platform } from "@/types/api";

export const syncApi = {
  getStats: async (platform: Platform, force = false): Promise<CachedStat> => {
    const { data } = await apiClient.get<CachedStat>(`/sync/${platform}`, {
      params: force ? { force: "true" } : undefined,
    });
    return data;
  },

  triggerSync: async (platform: Platform): Promise<CachedStat> => {
    const { data } = await apiClient.post<CachedStat>(`/sync/${platform}`);
    return data;
  },
};
