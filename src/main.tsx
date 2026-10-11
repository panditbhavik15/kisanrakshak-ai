import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "./index.css";
import App from "./App";
import { LanguageProvider } from "@/i18n/LanguageContext";
import { RoleProvider } from "@/lib/role";
import { TooltipProvider } from "@/components/ui/tooltip";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <LanguageProvider>
        <RoleProvider>
          <TooltipProvider delayDuration={200}>
            <App />
          </TooltipProvider>
        </RoleProvider>
      </LanguageProvider>
    </BrowserRouter>
  </StrictMode>
);
