import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";

import { platformApi } from "@/services/platformApi";
import { getApiErrorMessage } from "@/services/apiClient";
import type { Platform } from "@/types/api";

export function usePlatformHandles() {
  return useQuery({
    queryKey: ["platforms"],
    queryFn: platformApi.list,
  });
}

export function useLinkPlatform() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ platform, handle }: { platform: Platform; handle: string }) =>
      platformApi.link(platform, handle),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: ["platforms"] });
      toast.success(`Linked your ${variables.platform} handle.`);
    },
    onError: (error) => {
      toast.error(getApiErrorMessage(error));
    },
  });
}

export function useUnlinkPlatform() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (platform: Platform) => platformApi.unlink(platform),
    onSuccess: (_data, platform) => {
      queryClient.invalidateQueries({ queryKey: ["platforms"] });
      queryClient.removeQueries({ queryKey: ["sync", platform] });
      toast.success(`Removed your ${platform} handle.`);
    },
    onError: (error) => {
      toast.error(getApiErrorMessage(error));
    },
  });
}
