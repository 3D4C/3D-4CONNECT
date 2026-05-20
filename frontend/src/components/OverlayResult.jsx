import { React, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";

import Confetti from "./Confetti.jsx";

export default function OverlayResult(props) {
  const navigate = useNavigate();

  const [ready, setReady] = useState(false);
  const winner = props.gameResponse.winner;
  const localIdx = props.setupData.actorIds[0] === props.localId ? 0 : 1;
  const localWon = winner === localIdx;

  const [result, setResult] = useState("");

  useEffect(() => {
    document.getElementById("p0-box").classList.remove("p0-turn");
    document.getElementById("p1-box").classList.remove("p1-turn");

    if (localWon) {
      setResult("You won!");
    } else if (winner === null) {
      setResult("It's a draw!");
    } else {
      setResult("You lost.");
    }

    setReady(true);
  }, []);

  if (!ready) return null;

  return (
    <>
      {localWon && <Confetti />}

      <button
        type="button"
        className="canvas-overlay overlay-button-restart"
        onClick={() => navigate("/singleplayer")}
      >
        <img
          className="overlay-button-icon"
          src={require("../ressources/icons/restart_icon.png")}
          alt="restart icon"
        />
      </button>

      <div id="overlay-finished">
        <div className="row m-0 px-3 py-2" id="overlay-finished-header">
          <div className="col-9 p-0">
            <span className="overlay-finished-title unselectable-text">Game Over</span>
          </div>
          <div className="col-3 p-0 x-col align-items-center justify-content-end">
            <button
              type="button"
              className="btn-close btn-close-white"
              aria-label="Close"
              onClick={() => {
                document.getElementById("overlay-finished").style.visibility = "hidden";
              }}
            ></button>
          </div>
        </div>
        <div className="row m-0 p-5 pb-2">
          <span className="overlay-finished-result unselectable-text">{result}</span>
        </div>
      </div>
    </>
  );
}
