/* Monitoring provision site configuration. PUBLIC FILE: never put any secret, API key, token or community string here. */
window.PORTAL_CONFIG = {
  mode: "DEMO",
  base: "/monitoring",
  monitoringTo: "calamaro+monitoring@mail.grokbot.com",
  portalHome: "/",
  /* Giscus (comments). Fill after the monitoring repo exists, enable Discussions on it and run https://giscus.app for the ids. */
  giscus: { repo: "", repoId: "", category: "Announcements", categoryId: "" },
  /* GoatCounter site code. Empty = off (visitor counts stay "not collected"). */
  goatcounter: ""
};
