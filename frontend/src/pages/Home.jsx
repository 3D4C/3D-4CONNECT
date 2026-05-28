import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import logo from "../ressources/logos/preliminary_logo_white.png";

const GITHUB_URL = "https://github.com/3D4C/3D-4CONNECT";

const PREFETCH_ASSETS = [
  "/assets/refined_gameboard.glb",
  "/assets/ball.glb",
  "/assets/roof_garden_skybox.env",
];

const CREATORS = ["Eric", "David", "Lasse", "Benedikt"];

const STRENGTHS = [
  { label: "Easy",       value: 10 },
  { label: "Advanced",   value: 50 },
  { label: "Impossible", value: 100 },
];

export default function Home() {
  const navigate = useNavigate();
  const [hoveringPlay, setHoveringPlay] = useState(false);
  const [strength, setStrength] = useState(10); // default easy

  useEffect(() => {
    PREFETCH_ASSETS.forEach((href) => {
      const link = document.createElement("link");
      link.rel = "prefetch";
      link.href = href;
      document.head.appendChild(link);
    });
  }, []);

  const goPlay = () =>
    navigate("/singleplayerGame", {
      state: { firstTurn: 0, strength, agent: "mcts" },
    });

  return (
    <div className="landing-page" onClick={goPlay}>
      {/* Full-bleed background video */}
      <video
        className="landing-bg"
        src={`${process.env.PUBLIC_URL}/assets/area.mp4`}
        autoPlay
        loop
        muted
        playsInline
      />

      {/* Vignette */}
      <div className="landing-vignette" />

      {/* UI layer — stopPropagation so clicks inside don't trigger goPlay */}
      <div className="landing-ui" onClick={(e) => e.stopPropagation()}>

        {/* TOP-LEFT: Logo + title */}
        <div className="landing-corner landing-corner--tl" onClick={goPlay}>
          <img className="landing-logo" src={logo} alt="" />
          <p className="landing-title">Connect 4</p>
          <p className="landing-subtitle">3D Edition</p>
        </div>

        {/* TOP-RIGHT: How to play */}
        <div className="landing-corner landing-corner--tr">
          <p className="landing-howto-heading">How to play</p>
          <p className="landing-howto-step">Click a pole to drop your marble</p>
          <p className="landing-howto-step">Marbles stack from the bottom up</p>
          <p className="landing-howto-step">Connect 4 in any direction to win</p>
        </div>

        {/* CENTRE-BOTTOM: Play + strength picker on hover */}
        <div
          className="landing-play-wrap"
          onMouseEnter={() => setHoveringPlay(true)}
          onMouseLeave={() => setHoveringPlay(false)}
          onClick={goPlay}
        >
          <button className="landing-play" onClick={goPlay}>
            Play
          </button>

          <span className="landing-play-hint">Hover to change difficulty</span>

          <div className={`landing-strength ${hoveringPlay ? "landing-strength--visible" : ""}`}
            onClick={(e) => e.stopPropagation()}
          >
            {STRENGTHS.map((s) => (
              <span
                key={s.value}
                className={`landing-strength-opt ${strength === s.value ? "landing-strength-opt--active" : ""}`}
                onClick={(e) => { e.stopPropagation(); setStrength(s.value); }}
              >
                {s.label}
              </span>
            ))}
          </div>
        </div>

        {/* BOTTOM-LEFT: GitHub + rotating names */}
        <div className="landing-corner landing-corner--bl landing-credits">
          <a
            className="landing-github"
            href={GITHUB_URL}
            target="_blank"
            rel="noreferrer"
            onClick={(e) => e.stopPropagation()}
            aria-label="GitHub"
          >
            <svg className="landing-github-icon" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 0C5.37 0 0 5.37 0 12c0 5.3 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577
                0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61-.546-1.385-1.335-1.755
                -1.335-1.755-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236
                1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466
                -1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176
                0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405
                2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23
                1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22
                0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 21.795 24 17.295
                24 12c0-6.63-5.37-12-12-12z"/>
            </svg>
          </a>

          <div className="landing-names-ticker">
            {CREATORS.map((name) => (
              <span key={name} className="landing-name">{name}</span>
            ))}
          </div>
        </div>

      </div>
    </div>
  );
}
