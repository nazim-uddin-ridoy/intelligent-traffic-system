/**
 * Runtime Backend API Configuration for Decoupled Frontend (Vercel -> Azure Backend).
 *
 * Local development (served directly by FastAPI on localhost:8000):
 *   Leave API_BASE_URL empty ("") so requests go to the same origin.
 *
 * Production (Vercel frontend calling Microsoft Azure backend):
 *   Replace `AZURE_BACKEND_URL` below with your Azure App Service / VM HTTPS URL,
 *   for example: "https://bd-traffic-api.azurewebsites.net"
 */
(function () {
  const AZURE_BACKEND_URL = "https://13-235-117-47.sslip.io"; // <-- Live EC2 HTTPS Backend URL

  const isSameOriginDev =
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1";

  const savedOverride = (localStorage.getItem("API_BASE_URL") || "").trim();
  const baseUrl = (savedOverride || (isSameOriginDev ? "" : AZURE_BACKEND_URL)).replace(/\/+$/, "");

  window.API_BASE_URL = baseUrl;

  const BACKEND_PATH_RE =
    /^\/(api|evidence|challan-files|processed-videos|sample-videos|dataset|docs|manual|report)(\/|$|\.)/;

  window.apiUrl = function (path) {
    if (!path || typeof path !== "string") return path;
    if (!baseUrl) return path;
    if (path.startsWith("http://") || path.startsWith("https://") || path.startsWith("blob:")) {
      return path;
    }
    if (BACKEND_PATH_RE.test(path)) {
      return baseUrl + path;
    }
    return path;
  };

  if (baseUrl) {
    const nativeFetch = window.fetch.bind(window);
    window.fetch = function (input, init) {
      if (typeof input === "string") {
        return nativeFetch(window.apiUrl(input), init);
      }
      return nativeFetch(input, init);
    };

    const nativeOpen = window.open.bind(window);
    window.open = function (url, target, features) {
      return nativeOpen(typeof url === "string" ? window.apiUrl(url) : url, target, features);
    };

    const rewriteAttributes = (rootNode) => {
      if (!rootNode || !rootNode.querySelectorAll) return;
      rootNode.querySelectorAll("[src], [href]").forEach((el) => {
        if (el.hasAttribute("src")) {
          const val = el.getAttribute("src");
          if (BACKEND_PATH_RE.test(val)) {
            el.setAttribute("src", window.apiUrl(val));
          }
        }
        if (el.hasAttribute("href")) {
          const val = el.getAttribute("href");
          if (BACKEND_PATH_RE.test(val)) {
            el.setAttribute("href", window.apiUrl(val));
          }
        }
      });
    };

    document.addEventListener("DOMContentLoaded", () => {
      rewriteAttributes(document);
      const observer = new MutationObserver((mutations) => {
        mutations.forEach((m) => {
          m.addedNodes.forEach((node) => {
            if (node.nodeType === 1) rewriteAttributes(node);
          });
        });
      });
      observer.observe(document.body, { childList: true, subtree: true });
    });
  }
})();
