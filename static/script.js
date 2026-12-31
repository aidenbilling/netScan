async function refreshStatus() {
    try {
        const response = await fetch("/api/status");
        const data = await response.json();

        document.getElementById("status").textContent =
            data.status;

        document.getElementById("devices").textContent =
            data.devices;

        document.getElementById("clock").textContent =
            data.time;

    } catch (error) {
        document.getElementById("status").textContent =
            "OFFLINE";
    }
}

function startScan() {
    const message = document.getElementById("message");
    const logs = document.getElementById("logs");

    message.textContent = "SCANNER ENGINE NOT YET INSTALLED";

    logs.innerHTML +=
        "<p>> Scan requested</p>" +
        "<p>> Awaiting scanner engine integration</p>";
}

refreshStatus();

setInterval(refreshStatus, 2000);
