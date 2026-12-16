import { DiscordSDK } from "@discord/embedded-app-sdk";
import "./style.css";

const app = document.querySelector("#app");

app.innerHTML = `
  <main>
    <h1>Daily Games</h1>
    <p id="status">Connecting to Discord...</p>
  </main>
`;

const status = document.querySelector("#status");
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
    const response = await fetch("/health");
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
    status.textContent = "Connected to Discord, but the API health check failed.";
  }
}

connectToDiscord();