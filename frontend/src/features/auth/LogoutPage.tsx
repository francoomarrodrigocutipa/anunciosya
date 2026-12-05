import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";

import { LoadingState } from "../../components/ui/LoadingState";
import { useSession } from "./SessionContext";

export function LogoutPage() {
  const { logout } = useSession();
  const navigate = useNavigate();
  const started = useRef(false);

  useEffect(() => {
    if (started.current) {
      return;
    }
    started.current = true;
    logout().finally(() => {
      navigate("/anuncios", { replace: true });
    });
  }, [logout, navigate]);

  return (
    <main className="ay-container py-8">
      <LoadingState message="Cerrando sesión…" />
    </main>
  );
}
