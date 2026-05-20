const API_URL = process.env.REACT_APP_API_URL || "http://localhost:8080";

export async function callSetupGame(setupData) {
  try {
    const response = await fetch(`${API_URL}/setupGame/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(setupData),
    });

    if (!response.ok) {
      console.error("setupGame failed:", response.status);
      return { turn: 0, gameRunning: true, winner: null, lastMove: null, error: "server error" };
    }

    return await response.json();
  } catch (err) {
    console.error("setupGame network error:", err.message);
    return { turn: 0, gameRunning: true, winner: null, lastMove: null, error: "connection error" };
  }
}

export async function callMakeMove(gameEvent) {
  try {
    const response = await fetch(`${API_URL}/makeMove/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(gameEvent),
    });

    if (!response.ok) {
      console.error("makeMove failed:", response.status);
      return { turn: 0, gameRunning: true, winner: null, lastMove: null, error: "server error" };
    }

    return await response.json();
  } catch (err) {
    console.error("makeMove network error:", err.message);
    return { turn: 0, gameRunning: true, winner: null, lastMove: null, error: "connection error" };
  }
}
