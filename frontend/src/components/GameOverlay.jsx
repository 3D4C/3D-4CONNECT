import { React, useEffect } from "react";

import OverlayResult from "./OverlayResult";

export default function GameOverlay(props) {
  const setClippingBoxSize = (element, prefix) => {
    const height = element.offsetHeight;
    const width = element.offsetWidth;
    const adjustedWidth = width + 20;
    const adjustedHeight = height + 20;

    const doc = document.documentElement.style;
    doc.setProperty(`--rect-size-${prefix}-1`, `0px, ${adjustedWidth}px, 3px, 0px`);
    doc.setProperty(`--rect-size-${prefix}-2`, `0px, 3px, ${adjustedHeight}px, 0px`);
    doc.setProperty(`--rect-size-${prefix}-3`, `${adjustedHeight - 3}px, ${adjustedWidth}px, ${adjustedHeight}px, 0px`);
    doc.setProperty(`--rect-size-${prefix}-4`, `0px, ${adjustedWidth}px, ${adjustedHeight}px, ${adjustedWidth - 3}px`);
  };

  useEffect(() => {
    const timer = setTimeout(() => {
      const overlayP0 = document.getElementById("p0-box");
      const overlayP1 = document.getElementById("p1-box");
      if (!overlayP0 || !overlayP1) return;

      setClippingBoxSize(overlayP0, "p0");
      setClippingBoxSize(overlayP1, "p1");

      document.getElementById(`p0-box`).classList.add(`p0-turn`);
    }, 3000);
    return () => clearTimeout(timer);
  }, []);

  const gameRunning = props.gameResponse?.gameRunning ?? true;

  return (
    <div className="fill-space justify-content-center align-items-center">
      {gameRunning === false && (
        <OverlayResult
          setupData={props.setupData}
          gameResponse={props.gameResponse}
          localId={props.localId}
        />
      )}

      <div id="p0-box" className="canvas-overlay overlay-p0">
        {props.setupData.actorNames[0]}
      </div>

      <div id="p1-box" className="canvas-overlay overlay-p1">
        {props.setupData.actorNames[1]}
      </div>
    </div>
  );
}
