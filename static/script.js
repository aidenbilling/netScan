
async function updateDashboard() {

    try {

        const response = await fetch("/api/status");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Network request failed");
        }

        const network = data.network;

        // Network configuration
        document.getElementById("interface").textContent =
            network.interface;

        document.getElementById("local-ip").textContent =
            network.local_ip;

        document.getElementById("subnet").textContent =
            network.subnet;

        document.getElementById("gateway").textContent =
            network.gateway || "NOT AVAILABLE";


        // Overview cards
        document.getElementById("overview-ip").textContent =
            network.local_ip;

        document.getElementById("connection-status").textContent =
            "CONNECTED";


        // Network validation
        const statusElement =
            document.getElementById("network-status");

        if (data.network_valid) {

            statusElement.textContent = "NETWORK VALID";
            statusElement.className = "valid";

        } else {

            statusElement.textContent = "NETWORK INVALID";
            statusElement.className = "invalid";

        }

    }

    catch (error) {

        console.error("Dashboard update failed:", error);

        document.getElementById("connection-status").textContent =
            "ERROR";

        document.getElementById("network-status").textContent =
            "CONNECTION ERROR";

        document.getElementById("network-status").className =
            "invalid";

    }

}


// Initialise dashboard
document.addEventListener("DOMContentLoaded", () => {
    updateDashboard();
});
