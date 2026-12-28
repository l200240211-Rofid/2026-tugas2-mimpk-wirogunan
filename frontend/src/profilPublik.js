import { createContext, useContext } from "react";

export const ProfilPublikContext = createContext(null);

export function useProfilPublik() {
  return useContext(ProfilPublikContext);
}
