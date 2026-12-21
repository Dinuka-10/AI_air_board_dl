const $ = id => document.getElementById(id);

const connectionDot = $("connectionDot");
const connectionText = $("connectionText");
const handIndicator = $("handIndicator");
const handStatus = $("handStatus");
const gestureStatus = $("gestureStatus");
const customColor = $("customColor");
const toast = $("toast");

let toastTimer = null;


// ==========================================
// TOAST NOTIFICATION
// ==========================================

function showToast(message, type = "success") {

    toast.textContent = message;

    toast.classList.toggle("error", type === "error");

    toast.classList.add("show");

    clearTimeout(toastTimer);

    toastTimer = setTimeout(
        () => toast.classList.remove("show"),
        2500
    );
}


// ==========================================
// API REQUEST
// ==========================================

async function request(endpoint, data = null) {

    const options = {
        method: "POST"
    };

    if (data !== null) {

        options.headers = {
            "Content-Type": "application/json"
        };

        options.body = JSON.stringify(data);
    }

    const response = await fetch(endpoint, options);

    if (!response.ok) {

        const error = await response.json().catch(() => ({}));

        throw new Error(
            typeof error.detail === "string"
                ? error.detail
                : "Request failed"
        );
    }

    return response;
}


// ==========================================
// DRAWING TOOLS
// ==========================================

async function selectTool(tool) {

    try {

        await request("/api/tool", { tool });

        $("drawButton").classList.toggle(
            "active",
            tool === "draw"
        );

        $("eraseButton").classList.toggle(
            "active",
            tool === "erase"
        );

        $("toolStatus").textContent = tool.toUpperCase();

        // Update mouse cursor
        updateMouseCursorTool(tool);

        showToast(
            tool === "draw"
                ? "Drawing tool selected"
                : "Eraser selected"
        );

    } catch (error) {

        showToast(error.message, "error");
    }
}


// ==========================================
// COLORS
// ==========================================

async function selectColor(color) {

    try {

        await request("/api/color", { color });

        document.querySelectorAll(".color").forEach(button => {

            button.classList.toggle(
                "selected",
                button.dataset.color === color
            );

        });

        customColor.value = color;

        $("colorPreview").style.background = color;

        showToast("Color updated");

    } catch (error) {

        showToast(error.message, "error");
    }
}


document.querySelectorAll(".color").forEach(button => {

    button.addEventListener("click", () => {

        selectColor(button.dataset.color);

    });

});


customColor.addEventListener("change", () => {

    selectColor(customColor.value);

});


// ==========================================
// UNDO
// ==========================================

async function undoDrawing() {

    try {

        await request("/api/undo");

        showToast("Last stroke removed");

    } catch (error) {

        showToast(error.message, "error");
    }
}


// ==========================================
// CLEAR
// ==========================================

async function clearCanvas() {

    if (!confirm("Clear the entire drawing board?")) return;

    try {

        await request("/api/clear");

        showToast("Board cleared");

    } catch (error) {

        showToast(error.message, "error");
    }
}


// ==========================================
// SAVE
// ==========================================

async function saveDrawing() {

    try {

        showToast("Preparing your artwork...");

        const response = await request("/api/save");

        const url = URL.createObjectURL(await response.blob());

        const link = document.createElement("a");

        link.href = url;

        link.download = "airboard_artwork.png";

        document.body.appendChild(link);

        link.click();

        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

        showToast("Artwork downloaded!");

    } catch (error) {

        showToast(error.message, "error");
    }
}


// ==========================================
// ROUNDED MOUSE CURSOR
// ==========================================

const boardFeed = document.querySelector(".board-screen .feed");

const mouseCursor = document.createElement("div");

mouseCursor.className = "mouse-brush-cursor";

boardFeed.appendChild(mouseCursor);


// Follow mouse position
boardFeed.addEventListener("pointermove", event => {

    const rect = boardFeed.getBoundingClientRect();

    const x = event.clientX - rect.left;

    const y = event.clientY - rect.top;

    mouseCursor.style.left = `${x}px`;

    mouseCursor.style.top = `${y}px`;

});


// Update cursor when changing tools
function updateMouseCursorTool(tool) {

    mouseCursor.classList.remove(
        "drawing",
        "erasing"
    );

    if (tool === "draw") {

        mouseCursor.classList.add("drawing");

    } else if (tool === "erase") {

        mouseCursor.classList.add("erasing");

    }
}


// Hide cursor when mouse leaves board
boardFeed.addEventListener("pointerleave", () => {

    mouseCursor.style.display = "none";

});

boardFeed.addEventListener("pointerenter", () => {

    mouseCursor.style.display = "block";

});


// ==========================================
// VIEW SWITCHER
// ==========================================

document.querySelectorAll(".view-btn").forEach(button => {

    button.addEventListener("click", () => {

        $("stage").dataset.view = button.dataset.view;

        document.querySelectorAll(".view-btn").forEach(b => {

            b.classList.toggle(
                "active",
                b === button
            );

        });

    });

});


// ==========================================
// FULLSCREEN
// ==========================================

$("fullscreenBtn").addEventListener("click", async () => {

    try {

        if (document.fullscreenElement) {

            await document.exitFullscreen();

        } else {

            await document.documentElement.requestFullscreen();

        }

    } catch {

        showToast("Fullscreen is not available", "error");
    }

});


// ==========================================
// LIVE STATUS
// ==========================================

async function updateStatus() {

    try {

        const response = await fetch(
            "/api/status",
            { cache: "no-store" }
        );

        if (!response.ok) {
            throw new Error("Backend is not responding");
        }

        const data = await response.json();

        const connected = data.status === "Camera connected";

        connectionDot.classList.toggle(
            "connected",
            connected
        );

        connectionDot.classList.toggle(
            "disconnected",
            data.status === "Error"
        );

        connectionText.textContent = connected
            ? "System Connected"
            : data.status === "Error"
                ? "Camera Error"
                : data.status || "Connecting...";

        connectionText.title = data.error || "";

        handIndicator.classList.toggle(
            "detected",
            data.hand_detected
        );

        handStatus.textContent = data.hand_detected
            ? "Hand Detected"
            : "No Hand Detected";

        const gesture = (data.gesture || "idle").toLowerCase();

        gestureStatus.textContent = gesture.toUpperCase();

        document.querySelectorAll("[data-gesture]").forEach(item => {

            item.classList.toggle(
                "on",
                item.dataset.gesture === gesture
            );

        });

    } catch {

        connectionDot.classList.remove("connected");

        connectionDot.classList.add("disconnected");

        connectionText.textContent = "Disconnected";

        handIndicator.classList.remove("detected");

        handStatus.textContent = "Connection unavailable";

    } finally {

        setTimeout(updateStatus, 500);

    }
}


// ==========================================
// INITIALIZATION
// ==========================================

updateStatus();

updateMouseCursorTool("draw");