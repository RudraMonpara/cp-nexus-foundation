import { apiClient } from "@/services/apiClient";
import type { Platform, PlatformHandle } from "@/types/api";

export const platformApi = {
  list: async (): Promise<PlatformHandle[]> => {
    const { data } = await apiClient.get<PlatformHandle[]>("/platforms");
    return data;
  },

  link: async (platform: Platform, handle: string): Promise<PlatformHandle> => {
    const { data } = await apiClient.post<PlatformHandle>("/platforms", {
      platform,
      handle,
    });
    return data;
  },

  unlink: async (platform: Platform): Promise<void> => {
    await apiClient.delete(`/platforms/${platform}`);
  },
};
