import { DiscordSDK } from "@discord/embedded-app-sdk";
import "./style.css";

const app = document.querySelector("#app");

app.innerHTML = `
  <main class="activity">
    <header class="activity-header">
      <h1>Daily Games</h1>
      <p id="status" role="status">Connecting to Discord...</p>
    </header>

    <section class="games" aria-labelledby="games-heading">
      <h2 id="games-heading">Daily puzzles</h2>

      <div class="game-grid">
        <article class="game-card">
          <h3>Connections</h3>
          <p>Play the daily grouping puzzle.</p>
          <a href="https://www.nytimes.com/games/connections"
             target="_blank" rel="noopener noreferrer">Open Connections</a>
        </article>

        <article class="game-card">
          <h3>RNGdle</h3>
          <p>Play the daily RNGdle puzzle.</p>
          <a href="https://www.rngdle.com/"
             target="_blank" rel="noopener noreferrer">Open RNGdle</a>
        </article>

        <article class="game-card">
          <h3>Wordle</h3>
          <p>Open this Discord app separately in your server.</p>
        </article>

        <article class="game-card">
          <h3>Daily Word Wheel</h3>
          <p>Open this Discord app separately in your server.</p>
        </article>

        <article class="game-card">
          <h3>Krillion</h3>
          <p>Open this Discord app separately in your server.</p>
        </article>
      </div>
    </section>
  </main>
`;

const status = document.querySelector("#status");
const API_HEALTH_TIMEOUT_MS = 10_000;
const discordSdk = new DiscordSDK(
  import.meta.env.VITE_DISCORD_CLIENT_ID,
);

async function connectToDiscord() {
  try {
    await discordSdk.ready();
  } catch (error) {
    console.error("Discord SDK connection failed:", error);
    status.textContent = "Open this page as a Discord Activity to connect.";
    return;
  }

  status.textContent = "Connected to Discord. Checking the API...";

  try {
    const response = await fetch("/health", {
      signal: AbortSignal.timeout(API_HEALTH_TIMEOUT_MS),
    });
    if (!response.ok) {
      throw new Error(`API health check failed with HTTP ${response.status}.`);
    }

    const health = await response.json();
    if (health.status !== "ok") {
      throw new Error("API health check returned an unexpected response.");
    }

    status.textContent = "Connected to Discord. API is healthy.";
  } catch (error) {
    console.error("API health check failed:", error);
    const timedOut = error instanceof Error && error.name === "TimeoutError";
    status.textContent = timedOut
      ? "Connected to Discord, but the API health check timed out."
      : "Connected to Discord, but the API health check failed.";
  }
}

connectToDiscord();