import React, { useEffect } from "react";
import { BrowserRouter, Route, Routes, Navigate } from "react-router-dom";

import Home from "./pages/Home";
import Singleplayer from "./pages/Singleplayer";
import SingleplayerGame from "./pages/SingleplayerGame";
import Errors from "./pages/Errors";

import HeaderNav from "./components/HeaderNav";
import FooterNav from "./components/FooterNav";

const App = () => {
  useEffect(() => {
    let spinner = document.getElementById("spinner");
    if (spinner) spinner.className = "spinner-border ms-auto hide";
  }, []);

  return (
    <BrowserRouter>
      <div className="wrapper">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/home" element={<Navigate to="/" replace />} />
          <Route path="/singleplayer" element={<><HeaderNav /><Singleplayer /><FooterNav /></>} />
          <Route path="/singleplayerGame" element={<SingleplayerGame />} />
          <Route path="*" element={<><HeaderNav /><Errors /><FooterNav /></>} />
        </Routes>
      </div>
    </BrowserRouter>
  );
};

export default App;
