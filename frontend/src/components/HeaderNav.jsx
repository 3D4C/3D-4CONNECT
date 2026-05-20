import React from "react";
import { Link } from "react-router-dom";

function HeaderNav() {
  return (
    <header className="row m-0 px-3 custom-header">
      <div className="col-sm-7 m-0 d-flex justify-content-center justify-content-md-start align-items-center">
        <Link to="/home" className="nav-link fw-bold d-flex">
          <img src={require("../ressources/logos/preliminary_logo_white.png")} alt="logo" className="logo me-3" />
          <h3 className="my-auto unselectable-text">
            Connect 4&nbsp;
            <br className="responsive-break" /> <span className="theme-text">3D Edition</span>
          </h3>
        </Link>
      </div>
    </header>
  );
}

export default HeaderNav;
