import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Capacitor } from "@capacitor/core";
import { Icon, Sheet } from "./bits";

// In a browser: helps to put HeartEcho on the home screen, where it opens full screen like any app.
type InstallEvent = Event & { prompt: () => Promise<unknown> };
let offer: InstallEvent | null = null; // Chrome gives us a real "Install" button
if (typeof window !== "undefined")
  addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    offer = e as InstallEvent;
  });

export const onApple = () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.userAgent.includes("Mac") && navigator.maxTouchPoints > 1);
// (shown inside another page, like a Claude link, there is nothing to install)
const isInstalled = () => window.self !== window.top || Capacitor.isNativePlatform() || matchMedia("(display-mode: standalone)").matches || (navigator as { standalone?: boolean }).standalone === true;

export function GetApp() {
  const [installed, setInstalled] = useState(isInstalled);
  const [open, setOpen] = useState(false);
  useEffect(() => {
    const done = () => (setInstalled(true), setOpen(false));
    addEventListener("appinstalled", done);
    return () => removeEventListener("appinstalled", done);
  }, []);
  if (installed) return null;
  const start = () => {
    if (!offer) return setOpen(true);
    void offer.prompt();
    offer = null; // it works only once
  };
  return (
    <>
      <button className="chip" onClick={start}><Icon name="add" size={18} />Get the app</button>
      {open && createPortal(
        <Sheet onClose={() => setOpen(false)} label="Put HeartEcho on your home screen">
          <h2>Put HeartEcho on your home screen</h2>
          {onApple() ? (
            <ol className="steps">
              <li>Open this page in <b>Safari</b></li>
              <li>Tap <b>Share</b> <Icon name="share" size={20} /></li>
              <li>Choose <b>Add to Home Screen</b></li>
            </ol>
          ) : (
            <ol className="steps">
              <li>Open your browser's <b>menu</b></li>
              <li>Choose <b>Install</b> or <b>Add to Home screen</b></li>
            </ol>
          )}
          <div className="actions"><button className="main-button" onClick={() => setOpen(false)}>Got it</button></div>
        </Sheet>,
        document.querySelector(".app")!,
      )}
    </>
  );
}
