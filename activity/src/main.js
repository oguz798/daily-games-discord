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
        <details class="game-card" data-game="connections">
          <summary class="game-card__summary">
            <span class="game-card__art" aria-hidden="true">Co</span>
            <span class="game-card__heading">
              <span class="game-card__platform">Web puzzle</span>
              <span class="game-card__title">Connections</span>
            </span>
            <span class="game-card__toggle" aria-hidden="true">+</span>
          </summary>
          <div class="game-card__content">
            <p>Find four groups of related words.</p>
            <a class="game-link" href="https://www.nytimes.com/games/connections"
               target="_blank" rel="noopener noreferrer">Open Connections</a>
            <div class="game-card__submission">
              <label for="connections-result">Paste your result</label>
              <textarea id="connections-result" class="game-card__result" rows="3"
                placeholder="Paste your Connections share text here..."></textarea>
              <button class="game-card__submit" type="button" disabled>
                Submit
              </button>
              <p class="game-card__note">Open the browser -> Play -> Copy and Paste results.</p>
            </div>
          </div>
        </details>

        <details class="game-card" data-game="rngdle">
          <summary class="game-card__summary">
            <span class="game-card__art" aria-hidden="true">R</span>
            <span class="game-card__heading">
              <span class="game-card__platform">Web puzzle</span>
              <span class="game-card__title">RNGdle</span>
            </span>
            <span class="game-card__toggle" aria-hidden="true">+</span>
          </summary>
          <div class="game-card__content">
            <p>Play the daily RNGdle puzzle.</p>
            <a class="game-link" href="https://www.rngdle.com/"
               target="_blank" rel="noopener noreferrer">Open RNGdle</a>
            <div class="game-card__submission">
              <label for="rngdle-result">Paste your result</label>
              <textarea id="rngdle-result" class="game-card__result" rows="3"
                placeholder="Paste your RNGdle result text here..."></textarea>
              <button class="game-card__submit" type="button" disabled>
                Submit (coming soon)
              </button>
              <p class="game-card__note">Preview only - nothing is sent or saved yet.</p>
            </div>
          </div>
        </details>

        <details class="game-card" data-game="wordle">
          <summary class="game-card__summary">
            <span class="game-card__art" aria-hidden="true">W</span>
            <span class="game-card__heading">
              <span class="game-card__platform">Discord app</span>
              <span class="game-card__title">Wordle</span>
            </span>
            <span class="game-card__toggle" aria-hidden="true">+</span>
          </summary>
          <div class="game-card__content">
            <p>Open the Wordle app from your Discord server.</p>
            <p class="game-card__note">Its results are shared back into the channel.</p>
            <p class="game-card__note">
              Activity paste submission is not available yet for image-based results.
            </p>
          </div>
        </details>

        <details class="game-card" data-game="word-wheel">
          <summary class="game-card__summary">
            <span class="game-card__art" aria-hidden="true">DW</span>
            <span class="game-card__heading">
              <span class="game-card__platform">Discord app</span>
              <span class="game-card__title">Daily Word Wheel</span>
            </span>
            <span class="game-card__toggle" aria-hidden="true">+</span>
          </summary>
          <div class="game-card__content">
            <p>Open the Daily Word Wheel app from your Discord server.</p>
            <div class="game-card__submission">
              <label for="word-wheel-result">Paste your result</label>
              <textarea id="word-wheel-result" class="game-card__result" rows="3"
                placeholder="Paste your Daily Word Wheel result text here..." disabled></textarea>
              <button class="game-card__submit" type="button" disabled>
                Submit (coming soon)
              </button>
              <p class="game-card__note">Preview only - nothing is sent or saved yet.</p>
            </div>
          </div>
        </details>

        <details class="game-card" data-game="krillion">
          <summary class="game-card__summary">
            <span class="game-card__art" aria-hidden="true">K</span>
            <span class="game-card__heading">
              <span class="game-card__platform">Discord app</span>
              <span class="game-card__title">Krillion</span>
            </span>
            <span class="game-card__toggle" aria-hidden="true">+</span>
          </summary>
          <div class="game-card__content">
            <p>Open the Krillion app from your Discord server.</p>
            <div class="game-card__submission">
              <label for="krillion-result">Paste your result</label>
              <textarea id="krillion-result" class="game-card__result" rows="3"
                placeholder="Paste your Krillion result text here..." disabled></textarea>
              <button class="game-card__submit" type="button" disabled>
                Submit (coming soon)
              </button>
              <p class="game-card__note">Preview only - nothing is sent or saved yet.</p>
            </div>
          </div>
        </details>
      </div>
    </section>
  </main>
`;

const connectionsResultTextarea = document.querySelector("#connections-result");
const connectionsSubmitButton = document.querySelector(
  '[data-game="connections"] .game-card__submit',
);
const connectionsNote = document.querySelector(
  '[data-game="connections"] .game-card__note',
);
const status = document.querySelector("#status");
const API_HEALTH_TIMEOUT_MS = 10_000;
const discordSdk = new DiscordSDK(import.meta.env.VITE_DISCORD_CLIENT_ID);
let discordReady = false;
let discordAccessToken = "";

document.querySelectorAll("a.game-link").forEach((link) => {
  link.addEventListener("click", async (event) => {
    if (!discordReady) {
      return;
    }

    event.preventDefault();

    try {
      const result = await discordSdk.commands.openExternalLink({
        url: link.href,
      });
      if (result.opened === false) {
        status.textContent = "Discord did not open that game link.";
      }
    } catch (error) {
      console.error("Could not open game link:", error);
      status.textContent = "Could not open that game link from Discord.";
    }
  });
});

connectionsSubmitButton.addEventListener("click", async () => {
  const shareText = connectionsResultTextarea.value.trim();
  if (!discordReady || !discordAccessToken) {
    connectionsNote.textContent =
      "Wait for Discord connection before submitting.";
    return;
  }
  if (!shareText) {
    connectionsNote.textContent = "Paste your Connections share text first.";
    return;
  }

  connectionsSubmitButton.disabled = true;
  connectionsNote.textContent = "Submitting your Connections result...";

  try {
    const response = await fetch("/api/scores/connections", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${discordAccessToken}`,
      },
      body: JSON.stringify({ share_text: shareText }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : `Submission failed with HTTP ${response.status}.`,
      );
    }
    connectionsNote.textContent = `Connections result submitted successfully! \n Puzzle number: ${data.puzzle_number}, Score: ${data.score}, Guesses: ${data.score_unit}`;
  } catch (error) {
    connectionsNote.textContent =
      error instanceof Error
        ? `Connections submission failed: ${error.message}`
        : "Connections submission failed with an unknown error.";
  } finally {
    connectionsSubmitButton.disabled = false;
  }
});
async function connectToDiscord() {
  try {
    await discordSdk.ready();

    const { code } = await discordSdk.commands.authorize({
      client_id: import.meta.env.VITE_DISCORD_CLIENT_ID,
      response_type: "code",
      state: "",
      prompt: "none",
      scope: ["identify"],
    });

    const tokenResponse = await fetch("/api/token", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });

    if (!tokenResponse.ok) {
      throw new Error(
        `Token exchange failed with HTTP ${tokenResponse.status}.`,
      );
    }

    const tokenData = await tokenResponse.json();
    if (typeof tokenData.access_token !== "string") {
      throw new Error("The token response did not include an access token.");
    }

    await discordSdk.commands.authenticate({
      access_token: tokenData.access_token,
    });

    discordAccessToken = tokenData.access_token;
    discordReady = true;
    connectionsSubmitButton.disabled = false;
    connectionsNote.textContent =
      "Paste your Connections share text and submit it.";
  } catch (error) {
    console.error("Discord authentication failed:", error);
    status.textContent =
      error instanceof Error
        ? `Discord auth failed: ${error.message}`
        : "Discord auth failed with an unknown error.";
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
