import React, { useEffect, useState, useRef } from "react";
import { useLocation } from "react-router-dom";
import { v4 as uuidv4 } from "uuid";

import { callMakeMove, callSetupGame } from "../api/calls";
import { SceneComponent, createBallMesh } from "../components/SceneComponent";
import GameOverlay from "../components/GameOverlay";

export default function SingleplayerGame() {
  const { state } = useLocation();
  const { firstTurn, strength, agent } = state;
  const secondTurn = firstTurn === 0 ? 1 : 0;
  const [sessionId] = useState(uuidv4());

  const humanId = "player";
  const agentId = agent;
  const actorIds = [humanId, agentId];

  const humanName = "Player";
  const agentName = "Agent";
  const actorNames = [humanName, agentName];

  const humanScore = 0;
  const agentScore = strength / 100;
  const actorScores = [humanScore, agentScore];

  const setupData = {
    gamemode: "singleplayer",
    actorIds: [actorIds[firstTurn], actorIds[secondTurn]],
    actorNames: [actorNames[firstTurn], actorNames[secondTurn]],
    actorScores: [actorScores[firstTurn], actorScores[secondTurn]],
    sessionId: sessionId,
  };

  const [scene, setScene] = useState(null);
  const [gameEvent, setGameEvent] = useState(null);
  const [gameResponse, setGameResponse] = useState(null);
  const pendingMoveRef = useRef(false);

  // On Mount: Send Setup to Backend
  useEffect(() => {
    const setupGame = async () => {
      const response = await callSetupGame(setupData);
      setGameResponse(response);
    };
    setupGame();
  }, []);

  // On Move: Process player or AI move
  useEffect(() => {
    if (gameEvent === null) return;
    if (pendingMoveRef.current) return; // Prevent concurrent moves

    pendingMoveRef.current = true;
    const processMove = async () => {
      try {
        const response = await callMakeMove(gameEvent);
        setGameResponse(response);
      } finally {
        pendingMoveRef.current = false;
      }
    };

    processMove();
  }, [gameEvent]);

  // On Response: Render the ball
  useEffect(() => {
    if (gameResponse === null) return;
    if (gameResponse.lastMove === null) return;
    if (gameResponse?.error !== null) return;

    const turn = gameResponse.turn === 1 ? 0 : 1;
    const nextTurn = gameResponse.turn;

    createBallMesh(gameResponse.lastMove, turn, scene);

    document.getElementById(`p${turn}-box`).classList.remove(`p${turn}-turn`);
    document.getElementById(`p${nextTurn}-box`).classList.add(`p${nextTurn}-turn`);
  }, [gameResponse]);

  // Trigger AI move when it's the agent's turn
  useEffect(() => {
    if (gameResponse === null || !gameResponse?.gameRunning || gameResponse?.error !== null) return;

    const isAgentTurn = (gameResponse.turn === 1 && firstTurn === 0) || (gameResponse.turn === 0 && firstTurn === 1);
    if (isAgentTurn) {
      setGameEvent({
        actorId: agentId,
        coordinates: null,
        sessionId: sessionId,
      });
    }
  }, [gameResponse]);

  return (
    <div className="expander-game d-flex justify-content-center align-items-center">
      <SceneComponent setGameEvent={setGameEvent} setScene={setScene} localId={humanId} sessionId={sessionId} />
      <GameOverlay setupData={setupData} gameResponse={gameResponse} localId={humanId} />
    </div>
  );
}
