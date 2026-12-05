import { defineStore } from "pinia";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    access: "" as string,
    refresh: "" as string,
    loaded: false,
  }),
  getters: {
    isAuthenticated: (s) => Boolean(s.access),
  },
  actions: {
    load() {
      if (this.loaded) return;
      if (import.meta.client) {
        this.access = localStorage.getItem("carrental_access") || "";
        this.refresh = localStorage.getItem("carrental_refresh") || "";
      }
      this.loaded = true;
    },
    setTokens(access: string, refresh: string) {
      this.access = access;
      this.refresh = refresh;
      if (import.meta.client) {
        localStorage.setItem("carrental_access", access);
        localStorage.setItem("carrental_refresh", refresh);
      }
    },
    clear() {
      this.access = "";
      this.refresh = "";
      if (import.meta.client) {
        localStorage.removeItem("carrental_access");
        localStorage.removeItem("carrental_refresh");
      }
    },
  },
});
