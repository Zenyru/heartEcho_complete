import { createRoot } from "react-dom/client";
import { Capacitor } from "@capacitor/core";
import { StatusBar, Style } from "@capacitor/status-bar";
import "@fontsource-variable/outfit";
import "./ui/style.css";
import { App } from "./ui/App";

if (Capacitor.isNativePlatform()) void StatusBar.setStyle({ style: Style.Dark }).catch(() => {});
createRoot(document.getElementById("app")!).render(<App />);

// the opening logo fades once the app is ready
requestAnimationFrame(() => setTimeout(() => document.getElementById("intro")?.classList.add("gone"), 900));

// in a browser: keep a copy, so the app also opens without internet
if (import.meta.env.PROD && window.self === window.top && !Capacitor.isNativePlatform() && "serviceWorker" in navigator) void navigator.serviceWorker.register("./sw.js").catch(() => {});
