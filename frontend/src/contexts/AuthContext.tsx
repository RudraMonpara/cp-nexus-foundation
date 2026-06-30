import { createContext, useContext, useState, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";

import { authApi, type LoginPayload, type RegisterPayload } from "@/services/authApi";
import { getStoredToken, setStoredToken, clearStoredToken } from "@/utils/token";
import { getApiErrorMessage } from "@/services/apiClient";
import type { User } from "@/types/api";

interface AuthContextValue {
  user: User | undefined;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (payload: LoginPayload) => void;
  register: (payload: RegisterPayload) => void;
  logout: () => void;
  isLoginPending: boolean;
  isRegisterPending: boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [hasToken, setHasToken] = useState(() => Boolean(getStoredToken()));

  const { data: user, isLoading } = useQuery({
    queryKey: ["auth", "me"],
    queryFn: authApi.me,
    enabled: hasToken,
    retry: false,
  });

  const loginMutation = useMutation({
    mutationFn: authApi.login,
    onSuccess: (data) => {
      setStoredToken(data.access_token);
      setHasToken(true);
      queryClient.setQueryData(["auth", "me"], data.user);
      toast.success(`Welcome back, ${data.user.username}!`);
    },
    onError: (error) => {
      toast.error(getApiErrorMessage(error));
    },
  });

  const registerMutation = useMutation({
    mutationFn: authApi.register,
    onSuccess: (data) => {
      setStoredToken(data.access_token);
      setHasToken(true);
      queryClient.setQueryData(["auth", "me"], data.user);
      toast.success(`Welcome to CP Nexus, ${data.user.username}!`);
    },
    onError: (error) => {
      toast.error(getApiErrorMessage(error));
    },
  });

  const logout = () => {
    clearStoredToken();
    setHasToken(false);
    queryClient.setQueryData(["auth", "me"], undefined);
    queryClient.clear();
    toast.success("Signed out.");
  };

  const value: AuthContextValue = {
    user,
    isLoading: hasToken && isLoading,
    isAuthenticated: hasToken && Boolean(user),
    login: loginMutation.mutate,
    register: registerMutation.mutate,
    logout,
    isLoginPending: loginMutation.isPending,
    isRegisterPending: registerMutation.isPending,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
