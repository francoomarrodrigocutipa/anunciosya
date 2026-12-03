import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import { ApiError } from "../../lib/api/types";
import { authApi } from "./api";
import type { Advertiser, Credentials } from "./types";

interface SessionContextValue {
  advertiser: Advertiser | null;
  isLoading: boolean;
  initializationError: string | null;
  register: (credentials: Credentials) => Promise<Advertiser>;
  login: (credentials: Credentials) => Promise<Advertiser>;
  logout: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [advertiser, setAdvertiser] = useState<Advertiser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [initializationError, setInitializationError] = useState<string | null>(
    null,
  );

  useEffect(() => {
    let active = true;
    authApi
      .me()
      .then((current) => {
        if (active) {
          setAdvertiser(current);
        }
      })
      .catch((error: unknown) => {
        if (!active || (error instanceof ApiError && error.status === 401)) {
          return;
        }
        setInitializationError("No fue posible comprobar la sesión.");
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  const register = useCallback((credentials: Credentials) => {
    return authApi.register(credentials);
  }, []);

  const login = useCallback(async (credentials: Credentials) => {
    const current = await authApi.login(credentials);
    setAdvertiser(current);
    return current;
  }, []);

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } finally {
      setAdvertiser(null);
    }
  }, []);

  const value = useMemo(
    () => ({
      advertiser,
      isLoading,
      initializationError,
      register,
      login,
      logout,
    }),
    [advertiser, initializationError, isLoading, login, logout, register],
  );

  return (
    <SessionContext.Provider value={value}>{children}</SessionContext.Provider>
  );
}

export function useSession(): SessionContextValue {
  const context = useContext(SessionContext);
  if (!context) {
    throw new Error("useSession debe utilizarse dentro de SessionProvider.");
  }
  return context;
}
