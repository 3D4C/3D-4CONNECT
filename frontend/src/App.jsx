import React, { useEffect } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";

import Bootloader from "./pages/Bootloader";
import Home from "./pages/Home";
import Singleplayer from "./pages/Singleplayer";
import SingleplayerGame from "./pages/SingleplayerGame";
import Errors from "./pages/Errors";

import HeaderNav from "./components/HeaderNav";
import FooterNav from "./components/FooterNav";

const App = () => {
  useEffect(() => {
    let spinner = document.getElementById("spinner");
    spinner.className = "spinner-border ms-auto hide";
  }, []);

  return (
    <BrowserRouter>
      <div className="wrapper">
        <HeaderNav />
        <Routes>
          <Route path="/" element={<Bootloader />} />
          <Route path="/home" element={<Home />} />
          <Route path="/singleplayer" element={<Singleplayer />} />
          <Route path="/singleplayerGame" element={<SingleplayerGame />} />
          <Route path="*" element={<Errors />} />
        </Routes>
        <FooterNav />
      </div>
    </BrowserRouter>
  );
};

export default App;
