/* Monitoring provision site configuration. PUBLIC FILE: never put any secret, API key, token or community string here. */
window.PORTAL_CONFIG = {
  mode: "DEMO",
  base: "/monitoring",
  monitoringTo: "calamaro+monitoring@mail.grokbot.com",
  portalHome: "/",
  /* Client-side gate: SHA-256 hex compared in assets/gate.js. The password is not stored here. This is not real security. */
  gate: { hash: "8e6793051e7284cfd2355268f54d8f77078491c23dc9ad80dc9b8622ccfb3cb8" },
  /* Giscus comments: Discussions on this repo, Announcements category, mapped by pathname. */
  giscus: {
    repo: "universalportal-amoeoo/monitoring",
    repoId: "R_kgDOV_IvTA",
    category: "Announcements",
    categoryId: "DIC_kwDOV_IvTM4DMKnV"
  },
  /* GoatCounter site code. Empty = off (visitor counts stay "not collected"). */
  goatcounter: ""
};
