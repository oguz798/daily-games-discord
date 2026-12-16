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
    status.textContent = "Connected to the Discord Activity.";
  } catch (error) {
    console.error("Discord SDK connection failed:", error);
    status.textContent = "Open this page as a Discord Activity to connect.";
  }
}

connectToDiscord();