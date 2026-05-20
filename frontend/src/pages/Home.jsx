import { React } from "react";
import { useNavigate } from "react-router-dom";

function Home() {
  const navigate = useNavigate();

  return (
    <div className="landing-page">
      {/* Hero background image */}
      <div
        className="landing-hero"
        style={{ backgroundImage: `url(${process.env.PUBLIC_URL}/assets/hero-bg.jpeg)` }}
      />

      {/* Dark overlay for readability */}
      <div className="landing-overlay" />

      {/* Content */}
      <div className="landing-content">
        <div className="landing-top">
          <h1 className="landing-title">Connect 4</h1>
          <p className="landing-subtitle">3D Edition</p>
        </div>

        <div className="landing-middle">
          <p className="landing-description">
            A new dimension to the classic. Place your pieces on a 4&times;4&times;4 board
            and be the first to connect four in a row — horizontally, vertically, diagonally, or
            through the depth of the board.
          </p>

          <div className="landing-how-to-play">
            <div className="landing-rule">
              <span className="landing-rule-icon">&#9679;</span>
              <span>Click a pole to drop your marble</span>
            </div>
            <div className="landing-rule">
              <span className="landing-rule-icon">&#9679;</span>
              <span>Gravity stacks pieces from the bottom</span>
            </div>
            <div className="landing-rule">
              <span className="landing-rule-icon">&#9679;</span>
              <span>4 in a row in any direction wins</span>
            </div>
          </div>

          <button
            className="landing-play-btn"
            onClick={() => navigate("/singleplayer")}
          >
            Play Now
          </button>
        </div>

        <footer className="landing-footer">
          <span>Developed by Eric, David, Lasse and Benedikt</span>
        </footer>
      </div>
    </div>
  );
}

export default Home;
