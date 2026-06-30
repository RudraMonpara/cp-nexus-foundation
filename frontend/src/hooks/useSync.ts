import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";

import { syncApi } from "@/services/syncApi";
import { getApiErrorMessage } from "@/services/apiClient";
import type { Platform } from "@/types/api";

export function usePlatformStats(platform: Platform, enabled: boolean) {
  return useQuery({
    queryKey: ["sync", platform],
    queryFn: () => syncApi.getStats(platform),
    enabled,
    retry: false,
  });
}

export function useTriggerSync(platform: Platform) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => syncApi.triggerSync(platform),
    onSuccess: (data) => {
      queryClient.setQueryData(["sync", platform], data);
      toast.success(`${platform} stats synced.`);
    },
    onError: (error) => {
      toast.error(getApiErrorMessage(error));
    },
  });
}
