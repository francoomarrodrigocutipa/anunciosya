import { BrowserRouter } from "react-router-dom";

import { SessionProvider } from "../features/auth/SessionContext";
import { AppRouter } from "./AppRouter";

export function App() {
  return (
    <BrowserRouter>
      <SessionProvider>
        <AppRouter />
      </SessionProvider>
    </BrowserRouter>
  );
}
